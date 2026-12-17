"""Exercise source-only contracts in isolated copies, including their physical origins."""
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import tempfile

from analyze import HERE, ROOT, compile_probe
from source_contracts import inspect, preview

TOOLS = ROOT / "bin/linux/gcc"
MODULES = ["factory.prg", "prices.prg"]


def check(ok, evidence):
    if not ok:
        raise RuntimeError(evidence)


def execute(folder):
    for mode in ("-gc0", "-gc3"):
        subprocess.run([TOOLS / "hbmk2", "main.prg", *MODULES, "-quiet", "-q0", "-gtstd",
                        "-w3", "-es2", mode], cwd=folder, check=True, timeout=30)
        out = subprocess.check_output([folder / "main"], timeout=5, cwd=folder).split()
        check(out == b"12 45 12 12 preco 20".split(), out)
        print(mode, *[x.decode() for x in out])


def parity(folder):
    # Unlike probe parity, remove declarations from the control, preserving line numbers.
    for module in MODULES:
        path = folder / module
        original = path.read_bytes()
        bare = re.sub(rb'(?m)^#include "contracts.ch"|^DECLARE [^\n]+| AS HASH OF [A-Za-z]+', b"", original)
        check(bare != original, module)
        def compile_hrb(data):
            path.write_bytes(data)
            subprocess.run([TOOLS / "harbour", module, "-n", "-q0", "-gh", "-oout.hrb"],
                           cwd=folder, check=True, timeout=20)
            return (folder / "out.hrb").read_bytes()
        check(compile_hrb(bare) == compile_hrb(original), module)
        print("HRB identical without annotations", module)


def cli(folder, level):
    result = subprocess.run([sys.executable, "-B", HERE / "source_contracts.py", folder,
                             *MODULES, "--level", str(level)], capture_output=True, timeout=60)
    check(result.returncode == int(level == 2), result)
    return json.loads(result.stdout)["diagnostics"] if level else []


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    compile_probe(work)
    folder = work / "sample"
    shutil.copytree(HERE / "source", folder)
    report = inspect(folder, MODULES, work)
    check(not report["diagnostics"] and len(report["fields"]) == 10, report)
    execute(folder)
    parity(folder)
    for file, old, new, code in [
        ("prices.prg", '"preco"', '"precco"', "unknown-field"),
        ("prices.prg", '"preco"', "Campo()", "dynamic-key"),
        ("prices.prg", ":= 20", ':= "20"', "wrong-type"),
        ("prices.prg", "h[", "PRECO DE hFornecedor, h[", "shared-origin"),
        ("prices.prg", "OF Produto", "OF Ausente", "unresolved-contract"),
        ("factory.prg", '"preco"', '"Preco"', "missing-field"),
        ("contracts.ch", "AS NUMERIC", "AS CHARACTER", "wrong-type"),
    ]:
        path = folder / file
        original = path.read_text()
        check(old in original, file)
        path.write_text(original.replace(old, new, 1))
        bad = inspect(folder, MODULES, work)
        errors = bad["diagnostics"]
        check(code in {e["code"] for e in errors}, errors)
        if code == "unknown-field":
            check(cli(folder, 0) == [] and cli(folder, 1) == cli(folder, 2) == errors, errors)
        try:
            preview(folder, bad, "Produto", "preco", "precoVenda")
        except ValueError:
            pass
        else:
            raise AssertionError("unexpected preview")
        print("OK", code)
        path.write_text(original)
    rules, prices = folder / "prices.ch", folder / "prices.prg"
    header, source = rules.read_text(), prices.read_text()
    rules.write_text('#define TOKEN_PRECO "preco"\n' + header)
    prices.write_text(source.replace('hProduto[ "preco" ]', 'hProduto[ TOKEN_PRECO ]', 1)
                            .replace(', "preco" }', ', TOKEN_PRECO }'))
    mixed = inspect(folder, MODULES, work)
    check([d["code"] for d in mixed["diagnostics"]] == ["mixed-literal-origin"], mixed)
    print("OK shared field and ordinary text")
    rules.write_text(header)
    prices.write_text(source)
    changes = preview(folder, report, "Produto", "preco", "precoVenda")
    check(set(changes) == {"contracts.ch", "prices.ch", *MODULES}, changes)
    check(sum(data.count(b"precoVenda") for data in changes.values()) == 7, changes)
    for file, data in changes.items():
        (folder / file).write_bytes(data)
    updated = inspect(folder, MODULES, work)
    check(not updated["diagnostics"] and len(updated["fields"]) == 10, updated)
    for field in updated["fields"]:
        check(field["field"] == ("precoVenda" if field["shape"] == "PRODUTO" else "preco"), field)
    print("7 Produto edits, 3 Fornecedor references preserved")
    execute(folder)
    parity(folder)
