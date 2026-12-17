"""Compare nominal declarations to plain numbers, and edit only temporary copies."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys

from nominal_contracts import ROOT, build, inspect, origin

SRC = Path(__file__).with_name("nominal")
BIN = ROOT / "bin/linux/gcc"
MODULES = ["main.prg", "service.prg"]


def hrbs(folder):
    result = []
    for module in MODULES:
        subprocess.run([BIN / "harbour", module, "-gh", "-n", "-l", "-w3", "-es2", "-q0"],
                       cwd=folder, check=True, timeout=10)
        result.append((folder / Path(module).with_suffix(".hrb")).read_bytes())
    return result


def execute(folder):
    for mode in ("-gc0", "-gc3"):
        subprocess.run([BIN / "hbmk2", *MODULES, mode, "-w3", "-es2", "-gtstd", "-quiet", "-q0"],
                       cwd=folder, check=True, timeout=30)
        output = subprocess.check_output([folder / "main"], cwd=folder, timeout=10)
        assert output.split() == b"7 12 N N N 1525".split()


def change(file, old, new):
    path = folder / file
    text = path.read_text()
    assert text.count(old) == 1
    path.write_text(text.replace(old, new))


def scan(case):
    data = inspect(work, folder, MODULES)
    if out:
        (out / (case + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    return data


out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
if out:
    out.mkdir()
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    folder = work / "project"
    shutil.copytree(SRC, folder)
    data = scan("base")
    assert not data["issues"] and len(data["types"]) == 3
    baseline = hrbs(folder / "plain")
    assert hrbs(folder) == baseline
    execute(folder)
    print("OK plain and nominal -l HRBs", [hashlib.sha256(b).hexdigest() for b in baseline])

    # Edit by declaration identity, including two expansions of the shared .ch.
    target, = [t for t in data["types"] if t["name"] == "DINHEIRO"]
    refs = [r for r in data["references"] if r["declaration"] == target["source"]]
    sites = {origin(target["source"])} | {origin(r["source"]) for r in refs}
    assert len(refs) == 10 and len(sites) == 9
    for file, start, end in sorted(sites, reverse=True):
        path = folder / file
        raw = path.read_bytes()
        assert raw[start:end] == b"Dinheiro"
        path.write_bytes(raw[:start] + b"Centavos" + raw[end:])
    renamed = scan("renamed")
    assert not renamed["issues"] and hrbs(folder) == baseline
    assert {t["name"] for t in renamed["types"]} == {"CLIENTEID", "PRODUTOID", "CENTAVOS"}
    execute(folder)
    print("OK 9 physical edits, shared header, both backends and identical HRBs after rename")

    for case, file, old, new, expected in [
        ("swap", "main.prg", "cliente, produto,", "produto, cliente,", ["argument-1", "argument-2"]),
        ("raw", "main.prg", "NOVO ClienteId( 7 )", "7", ["initializer"]),
        ("retag", "main.prg", "NOVO ProdutoId( 12 )", "NOVO ProdutoId( cliente )", ["constructor-input"]),
        ("string", "main.prg", "NOVO ClienteId( 7 )", 'NOVO ClienteId( "7" )', ["constructor-input"]),
        ("mixed", "main.prg", "preco + taxa", "preco + produto", ["mixed-operands"]),
        ("sumIds", "main.prg", "preco + taxa", "cliente + cliente", ["operator-+"]),
        ("multiply", "main.prg", "preco + taxa", "preco * taxa", ["operator-*"]),
        ("subtract", "main.prg", "preco + taxa", "preco - taxa", []),
        ("erase", "main.prg", "BASE NUMERICA( total )", "total", ["initializer"]),
        ("increment", "main.prg", "   RETURN", "   cliente++\n   RETURN", ["unary-++"]),
        ("assignment", "main.prg", "   RETURN", "   cliente := produto\n   RETURN", ["assignment"]),
        ("result", "service.prg", "RETURN valor", "RETURN cliente", ["return"]),
        ("homonyms", "service.prg", "dominio.ch", "outro.ch",
         ["cross-module-signature", "argument-1", "argument-2", "argument-3", "initializer"]),
    ]:
        shutil.copytree(SRC, folder, dirs_exist_ok=True)
        if case == "homonyms":
            shutil.copy(folder / "dominio.ch", folder / "outro.ch")
        change(file, old, new)
        errors = [x["reason"] for x in scan(case)["issues"] if x["status"] == "error"]
        assert errors == expected, (case, errors)
        print(case, errors)

    shutil.copytree(SRC, folder, dirs_exist_ok=True)
    assert not inspect(work, folder, ["once.prg"])["issues"]
    for mode in ("-gc0", "-gc3"):
        subprocess.run([BIN / "hbmk2", "once.prg", mode, "-w3", "-es2", "-gtstd", "-quiet", "-q0"],
                       cwd=folder, check=True, timeout=30)
        assert subprocess.check_output([folder / "once"], cwd=folder, timeout=10).split() == [b"1", b"1"]
    print("OK single evaluation with observable side effect")
