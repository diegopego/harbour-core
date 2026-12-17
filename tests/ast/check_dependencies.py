"""Compare every persisted answer after separate processes update the same real project."""
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from time import perf_counter
import zlib

from reopen import ROOT, build

HERE = Path(__file__).parent.resolve()


def answers(path):
    with sqlite3.connect(path) as db:
        return {(table, *keys): json.loads(zlib.decompress(value))
                for table in ("symbols", "semantic")
                for *keys, value in db.execute("SELECT * FROM " + table)}


def refresh(path):
    args = [sys.executable, "-B", HERE / "reopen.py", path, root, *modules, "--update",
            "--probe", work / "bindings", "-I" + str(ROOT / "contrib" / extra)]
    start = perf_counter()
    report = json.loads(subprocess.check_output(args, timeout=90))
    report["elapsed_ms"] = round(1000 * (perf_counter() - start), 2)
    return report


def check(label, rebuilt, analyzed):
    report = refresh(database)
    assert sorted(report["rebuilt"]) == sorted(rebuilt), report
    assert report["analyzed"] == sorted(analyzed), report
    fresh = work / (label + ".sqlite")
    full = refresh(fresh)
    left, right = answers(database), answers(fresh)
    diff = [key for key in left.keys() | right.keys() if left.get(key) != right.get(key)]
    assert not diff, (label, len(diff), diff[:4])
    stats[label] = dict(incremental=report, full_ms=full["elapsed_ms"],
                        full_peak_mib=full["peak_mib"], compared=len(left))


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    extra = "hbssl"
    root = work / "hbtip"
    shutil.copytree(ROOT / "contrib/hbtip", root, ignore=shutil.ignore_patterns("obj", "lib"))
    modules = [line for line in (root / "hbtip.hbp").read_text().splitlines() if line.endswith(".prg")]
    database = work / "active.sqlite"
    stats = {"initial": refresh(database)}
    encoder = root / "encoder.prg"
    raw = encoder.read_bytes()
    body = raw.replace(b'CASE "base64"', b'CASE "base64test"')
    assert body != raw
    encoder.write_bytes(body)
    check("body", ["encoder.prg"], ["encoder.prg"])
    signature = body.replace(b"FUNCTION tip_GetEncoder( cMode )", b"FUNCTION tip_GetEncoder( cMode, extra )")
    assert signature != body
    encoder.write_bytes(signature)
    check("signature", ["encoder.prg"], ["encoder.prg", "mail.prg"])
    encoder.write_bytes(signature.replace(b"FUNCTION tip_GetEncoder(", b"FUNCTION AlternativeEncoder("))
    check("removed", ["encoder.prg"], ["encoder.prg", "mail.prg"])
    encoder.write_bytes(raw)
    check("introduced", ["encoder.prg"], ["encoder.prg", "mail.prg"])
    header = root / "tip.ch"
    header.write_bytes(header.read_bytes().replace(b"TIP_RW  2", b"TIP_RW  3"))
    pair = ["ftpcli.prg", "smtpcli.prg"]
    check("shared", pair, pair)
    root = work / "classes"
    shutil.copytree(HERE / "messages", root)
    modules = ["main.prg", "models.prg", "extension.prg"]
    extra = "xhb"
    database = work / "classes.sqlite"
    refresh(database)
    model = root / "models.prg"
    original = model.read_bytes()
    model.write_bytes(original.replace(b"METHOD Valor() INLINE 10", b"METHOD Outro() INLINE 10"))
    check("selector", ["models.prg"], ["models.prg", "main.prg"])
    model.write_bytes(original.replace(b"Especial FROM Esquerda", b"Especial FROM Direita"))
    check("parent", ["models.prg"], modules)

    root = work / "ranges"
    shutil.copytree(HERE / "nominal/ranges", root)
    shutil.copy(HERE / "nominal/nominal.ch", work)
    modules = ["main.prg", "cotar.prg", "desconto.prg", "validate.prg"]
    database = work / "ranges.sqlite"
    refresh(database)
    service = root / "desconto.prg"
    service.write_bytes(service.read_bytes().replace(b"AS Percentual", b"AS Temperatura"))
    check("nominal", ["desconto.prg"], modules[:3])
    issues = answers(database)["semantic", "contracts", ""]["issues"]
    assert any(i["module"] == "cotar.prg" and i["reason"] == "argument-1" for i in issues), issues
    print(json.dumps(stats, indent=2))
