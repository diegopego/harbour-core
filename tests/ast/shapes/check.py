"""End-to-end exercise in an isolated copy. Never modify the input project."""
from analyze import HERE, ROOT, analyze, compile_probe
from pathlib import Path
import json
import shutil
import subprocess
import tempfile


def check(condition, evidence):
    if not condition:
        raise RuntimeError(evidence)


def execute(folder):
    for mode in ("-gc0", "-gc3"):
        subprocess.run([ROOT / "bin/linux/gcc/hbmk2", "main.prg", "prices.prg", "factory.prg",
                        "-quiet", "-q0", "-gtstd", mode], cwd=folder, check=True, timeout=30)
        output = subprocess.check_output([folder / "main"], cwd=folder, timeout=5)
        check(output.split() == b"12 45 12 12 preco 20".split(), output)
        print(mode, " ".join(output.decode().split()))


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    compile_probe(work)
    folder = work / "sample"
    shutil.copytree(HERE, folder)
    spec = json.loads((folder / "contracts.json").read_text())
    report = analyze(folder, spec, work)
    check(not report["diagnostics"] and len(report["fields"]) == 8, report)
    print("HRB parity for both contracted modules, 8 references")
    execute(folder)
    for file, old, new, code in [
        ("prices.prg", '"preco"', '"precco"', "unknown-field"),
        ("prices.prg", '"preco"', "Campo()", "dynamic-key"),
        ("prices.prg", ":= 20", ':= "20"', "wrong-type"),
        ("prices.prg", "h[", "PRECO DE hFornecedor, h[", "shared-origin"),
        ("prices.prg", "LOCAL h := hProduto", "LOCAL h := hProduto\n   h := hFornecedor", "unsupported-statement"),
        ("factory.prg", '"preco"', '"Preco"', "missing-field"),
        ("factory.prg", '=> 12', '=> .F.', "wrong-type"),
    ]:
        path = folder / file
        original = path.read_text()
        path.write_text(original.replace(old, new, 1))
        errors = analyze(folder, spec, work)["diagnostics"]
        check(code in {e["code"] for e in errors}, (code, errors))
        print(file, code, "OK")
        path.write_text(original)

    # Only the known fixture has a closed list of uses. No general source editor.
    locations = {(r["source"]["file"], r["source"]["start"], r["source"]["end"])
                 for r in report["fields"] if r["shape"] == "Produto"}
    check(len(locations) == 6 and {x[0] for x in locations} ==
          {"prices.ch", "prices.prg", "factory.prg"}, locations)
    for filename, start, end in sorted(locations, reverse=True):
        path = folder / filename
        data = path.read_bytes()
        check(data[start:end] == b"preco", data)
        path.write_bytes(data[:start] + b"precoVenda" + data[end:])
    spec["shapes"]["Produto"] = {"precoVenda": "NUMERIC"}
    updated = analyze(folder, spec, work)
    check(not updated["diagnostics"] and len(updated["fields"]) == 8, updated)
    check(all(f["field"] == ("precoVenda" if f["shape"] == "Produto" else "preco")
              for f in updated["fields"]), updated)
    print("Renamed 6 Produto occurrences, preserved 2 Fornecedor occurrences")
    execute(folder)
