"""Cross-module tests run exclusively in temporary copies."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from analyze import HERE, ROOT, compile_probe
from flow import trace
from http_inventory import inventory


def check(condition, evidence):
    if not condition:
        raise RuntimeError(evidence)


def execute(folder):
    for mode in ("-gc0", "-gc3"):
        subprocess.run([ROOT / "bin/linux/gcc/hbmk2", "main.prg", "order.prg", "catalog.prg",
                        "billing.prg", "-quiet", "-q0", "-gtstd", mode], cwd=folder,
                       check=True, timeout=30)
        output = subprocess.check_output([folder / "main"], cwd=folder, timeout=5)
        check(output.split() == b"12 45 preco".split(), output)
        print(mode, " ".join(output.decode().split()))


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    compile_probe(work)
    folder = work / "sample"
    shutil.copytree(HERE / "flow", folder)
    spec = json.loads((folder / "contracts.json").read_text())
    baseline = trace(folder, spec, work)
    check(not baseline["diagnostics"] and len(baseline["fields"]) == 4, baseline)
    check(baseline["calls"][-1]["arguments"] == {"X": "Produto", "Y": "Servico"}, baseline)
    execute(folder)
    order = folder / "order.prg"
    original = order.read_text()
    old = "Calcular( Repassar( outro ), CriarServico() )"
    swapped = "Calcular( CriarServico(), Repassar( outro ) )"
    order.write_text(original.replace(old, swapped))
    reverse = trace(folder, spec, work)
    check(not reverse["diagnostics"] and reverse["calls"][-1]["arguments"] ==
          {"X": "Servico", "Y": "Produto"}, reverse)
    check([f["shape"] for f in reverse["fields"] if f["source"]["file"] == "price.ch"]
          == ["Servico"], reverse)
    print("OK reversed arguments")

    for path, before, after, code in [
        ("order.prg", old, "{ " + old + ", " + swapped + " }", "shared-origin"),
        ("order.prg", "RETURN h", "RETURN Repassar( h )", "recursive-call"),
        ("order.prg", "Repassar( outro )", "Externo( outro )", "unresolved-call"),
        ("order.prg", "Repassar( outro )", "Repassar( @outro )", "unsupported-expression"),
        ("billing.prg", 'y[ "preco" ]', 'y[ Chave() ]', "dynamic-key"),
        ("billing.prg", 'y[ "preco" ]', 'y[ "valor" ]', "unknown-field"),
        ("billing.prg", "VALOR DE a", 'a[ "inexistente" ]', "unknown-field"),
    ]:
        order.write_text(original)
        target = folder / path
        text = target.read_text()
        target.write_text(text.replace(before, after, 1))
        result = trace(folder, spec, work)
        errors = result["diagnostics"]
        check(errors and all(e["code"] == code for e in errors), errors)
        if code == "shared-origin":
            check({e["source"]["file"] for e in errors} == {"price.ch", "billing.prg"}, errors)
        print("OK", code)
        target.write_text(text)

    # Constrained edit in the closed fixture, never in the input checkout.
    edits = [f["source"] for f in baseline["fields"] if f["shape"] == "Produto"]
    check(len(edits) == 2 and {e["file"] for e in edits} == {"catalog.prg", "price.ch"}, edits)
    for edit in edits:
        target = folder / edit["file"]
        text = target.read_bytes()
        a, b = edit["start"], edit["end"]
        check(text[a:b] == b"preco", edit)
        target.write_bytes(text[:a] + b"precoVenda" + text[b:])
    spec["shapes"]["Produto"] = {"precoVenda": "NUMERIC"}
    changed = trace(folder, spec, work)
    check(not changed["diagnostics"] and len(changed["fields"]) == 4, changed)
    execute(folder)
    stats, keys = inventory(work)
    check(sum(stats.values()) == 48 and sum(keys.values()) == 46, (stats, keys))
    print(stats, keys)
