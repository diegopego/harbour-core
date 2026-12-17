"""Exercise static and explicit runtime checks with unmodified Harbour code generation."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

from nominal_contracts import ROOT, build, inspect

SRC = Path(__file__).resolve().parent / "nominal"
BIN = ROOT / "bin/linux/gcc"
out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
if out:
    out.mkdir()


def scan(name, modules, expected):
    data = inspect(work, folder, modules)
    if out:
        (out / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    errors = [item["reason"] for item in data["issues"] if item["status"] == "error"]
    assert errors == expected, (name, data["issues"])
    return data


def hrb(module):
    subprocess.run([BIN / "harbour", module, "-n", "-l", "-gh", "-p", "-p+", "-w3",
                    "-es2", "-q0"], cwd=folder, check=True, timeout=10)
    if out:
        for ext in (".ppo", ".ppt"):
            shutil.copy(folder / Path(module).with_suffix(ext), out)
    return (folder / Path(module).with_suffix(".hrb")).read_bytes()


def execute(mode):
    subprocess.run([BIN / "hbmk2", "main.prg", "validate.prg", "-gtstd", mode, "-w3",
                    "-es2", "-q0", "-quiet"], cwd=folder, timeout=30, check=True)
    return subprocess.check_output([folder / "main"], cwd=folder, timeout=5)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    folder = work / "sample"
    shutil.copytree(SRC / "ranges", folder)
    shutil.copy(SRC / "nominal.ch", work)
    modules = ["main.prg", "validate.prg"]
    data = scan("base", modules, [])
    assert not data["issues"]
    assert [t["range"] for t in data["types"]] == [[0, 100], [-10, 40]]
    assert len([r for r in data["references"] if r["role"] == "validate"]) == 1
    plain = hrb("plain.prg")
    assert hrb("static.prg") == plain and b"PMRANGECHECK" not in plain
    assert b"PMRANGECHECK" in hrb("main.prg")
    print("OK no implicit call, identical -l HRBs", hashlib.sha256(plain).hexdigest())
    for mode in ("-gc0", "-gc3"):
        result = execute(mode)
        assert result.split() == (b"0 100 -10 ok 0 1 ok 100 1 ok 12.5 1 " + b"erro Percentual 1 " * 4).split()
        if out:
            (out / ("runtime" + mode + ".txt")).write_bytes(result)
    print("OK inclusive endpoints, fraction, negative bound, wrong types, single evaluation")

    src = folder / "static.prg"
    base = src.read_text()
    for name, expr, issue in [
        ("min", "0", None), ("max", "100", None), ("fraction", "0.125", None),
        ("below", "-0.01", "outside-range"), ("above", "100.01", "outside-range"),
        ("text", '"50"', "constructor-input"), ("sum", "60 + 50", "outside-range"),
        ("sub", "90 - 100", "outside-range"), ("product", "10 * 10", None),
        ("group", "2 * ( 60 - 10 )", None), ("big", "2147483647 + 1", "validation-required"),
        ("division", "100 / 2", "validation-required"),
        ("external", "Receber()", "validation-required"),
    ]:
        src.write_text(base.replace("100", expr))
        scan(name, ["static.prg"], [issue] if issue else [])
    src.write_text(base.replace("NOVO Percentual( 100 )", "Receber()"))
    scan("direct", ["static.prg"], ["validation-required"])
    src.write_text(base.replace("NOVO Percentual( 100 )", "VALIDAR Percentual( Receber() )"))
    scan("explicit", ["static.prg"], [])
    src.write_text(base)
    domain = folder / "domain.ch"
    original = domain.read_text()
    domain.write_text(original.replace("0 TO 100", "0 TO 99"))
    scan("changed", ["static.prg"], ["outside-range"])
    for name, interval in (("reversed", "101 TO 100"), ("formula", "0 TO 50 + 50")):
        domain.write_text(original.replace("0 TO 100", interval))
        scan(name, ["static.prg"], ["invalid-range"])
    print("OK changing the .ch alone invalidates the literal, invalid bounds and unknown inputs diagnosed")
