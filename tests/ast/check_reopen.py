"""Linux/GCC. Update each snapshot in a separate process, on disposable sources."""
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from time import perf_counter

from disk_index import lookup, StaleIndex
from messages import Messages
from nominal_contracts import build, inspect
from project_symbols import ROOT, Project
from selector_plan import plan

HERE = Path(__file__).resolve().parent
stats = {}


def refresh(label, expected, failed=False):
    command = [sys.executable, "-B", HERE / "reopen.py", database, root, *modules,
               *["-I" + str(p) for p in includes], "--update", "--probe", work / "bindings"]
    start = perf_counter()
    p = subprocess.run(command, capture_output=True, timeout=90)
    total = round(1000 * (perf_counter() - start), 2)
    if failed:
        assert p.returncode and b"RuntimeError" in p.stderr
        return
    assert not p.returncode, p.stderr[-1200:]
    row = json.loads(p.stdout)
    assert sorted(row["rebuilt"]) == sorted(expected), (label, row)
    stats[label] = dict(row, process_ms=total)


def compare(target, method, nominal=False):
    # Independent compiler passes without restored units.
    project = Project(work, root, modules, [()], includes)
    messages = Messages(work, root, modules, includes)
    live = [project.find(*target), messages.find(method)]
    saved = [lookup(database, root, modules, *target, includes=includes),
             lookup(database, root, modules, "", method, includes=includes, semantic="method")]
    if nominal:
        live.append(inspect(work, root, modules))
        saved.append(lookup(database, root, modules, "", "", semantic="contracts"))
    assert saved == json.loads(json.dumps(live))
    return saved


def run(mode):
    subprocess.run([ROOT / "bin/linux/gcc/hbmk2", *modules, "-gtstd", "-w3", "-es2", "-q0",
                    "-quiet", mode, "-o" + str(work / "demo")], cwd=root, check=True, timeout=45)
    return subprocess.check_output([work / "demo"], timeout=5)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    root = work / "hbtip"
    shutil.copytree(ROOT / "contrib/hbtip", root, ignore=shutil.ignore_patterns("obj", "lib"))
    modules = [s for s in (root / "hbtip.hbp").read_text().splitlines() if s.endswith(".prg")]
    includes = [ROOT / "contrib/hbssl"]
    database = work / "tip.db"
    refresh("hbtip", modules)
    refresh("unchanged", [])
    assert stats["unchanged"]["unchanged"]
    tip = root / "tip.ch"
    tip.write_bytes(tip.read_bytes().replace(b"TIP_RW  2", b"TIP_RW  3"))
    refresh("shared", ["ftpcli.prg", "smtpcli.prg"])
    compare(("encoder.prg", "tip_GetEncoder"), "Encode")
    encoder = root / "encoder.prg"
    encoder.write_bytes(b"// shifted locations\n" + encoder.read_bytes())
    refresh("single", ["encoder.prg"])
    compare(("encoder.prg", "tip_GetEncoder"), "Encode")

    database = work / "mixed.db"
    root = work / "mixed"
    shutil.copytree(HERE / "nominal/ranges", root)
    shutil.copy(HERE / "nominal/nominal.ch", work)
    modules = ["main.prg", "cotar.prg", "desconto.prg", "validate.prg", "politica.prg"]
    includes = []
    shutil.copytree(HERE / "nominal/mixed", root, dirs_exist_ok=True)
    baseline = run("-gc0")
    refresh("mixed", modules)
    report = compare(("desconto.prg", "Desconto"), "Limitar", True)
    assert not report[2]["issues"], report[2]["issues"]
    assert report[1]["sends"] and report[1]["declarations"]
    index = Messages(work, root, modules)
    proposal = plan(index, root, ["Politica"], "Limitar", "Conferir")
    assert not proposal["conflicts"], proposal
    assert {r["file"] for r in proposal["proposals"]} == {"politica.prg", "regra.ch", "desconto.prg"}, proposal
    for r in reversed(proposal["proposals"]):
        p = root / r["file"]
        raw = p.read_bytes()
        p.write_bytes(raw[:r["start"]] + b"Conferir" + raw[r["end"]:])
    refresh("method", ["politica.prg", "desconto.prg"])
    compare(("desconto.prg", "Desconto"), "Conferir", True)
    edits = Project(work, root, modules, [()]).preview("desconto.prg", "Desconto", "CalcularTaxa")
    assert set(edits) == {"api.ch", "cotar.prg", "desconto.prg"}, edits.keys()
    for file, data in edits.items():
        (root / file).write_bytes(data)
    refresh("function", modules[:3])
    renamed = compare(("desconto.prg", "CalcularTaxa"), "Conferir", True)
    assert not renamed[2]["issues"]
    assert run("-gc0") == run("-gc3") == baseline
    with sqlite3.connect(database) as db:
        assert not db.execute("SELECT 1 FROM semantic WHERE name='LIMITAR'").fetchone()
        assert not db.execute("SELECT 1 FROM symbols WHERE name='DESCONTO'").fetchone()
    domain = root / "domain.ch"
    domain.write_bytes(domain.read_bytes().replace(b"0 TO 100", b"0 TO 99"))
    refresh("bounds", modules[:3])
    changed = compare(("desconto.prg", "CalcularTaxa"), "Conferir", True)
    assert [e["reason"] for e in changed[2]["issues"]] == ["outside-range"]
    main, final = root / "main.prg", root / "politica.prg"
    a, b = main.read_bytes(), final.read_bytes()
    main.write_bytes(b"// changed\n" + a)
    final.write_bytes(b"#error intentional\n")
    refresh("failure", [], failed=True)
    try:
        lookup(database, root, modules, "", "", semantic="contracts")
    except StaleIndex:
        pass
    else:
        raise AssertionError("served a stale report")
    main.write_bytes(a)
    final.write_bytes(b)
    refresh("rollback", [])
    assert lookup(database, root, modules, "", "", semantic="contracts") == changed[2]
    print(json.dumps(stats, indent=2))
