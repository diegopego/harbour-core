"""Real hbmk2 plans and builds. No program execution."""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

core = Path(__file__).resolve().parents[3]
hbmk = core / "bin/linux/gcc/hbmk2"
t = Path(sys.argv[1])
work = t / "multi"
work.mkdir()
root = work / "app"
root.mkdir()
sources = {"main.prg": "PROCEDURE Main()\n   LOCAL b := 1\n   LOCAL a := MyFunc( b )\n   ? a + 20\n   RETURN\n",
           "middle.prg": "FUNCTION MyFunc( p )\n   LOCAL x := MyFunc1( p )\n   RETURN x\n",
           "leaf.prg": "FUNCTION MyFunc1( p )\n   RETURN p + 1\n",
           "other.prg": "FUNCTION MyFunc1( p )\n   RETURN p + 2\n"}
for name, text in sources.items():
    (root / name).write_text(text)
hbp = root / "app.hbp"
config = root / "choice.hbc"
cli = [t / "current/bin/hbci", "--project", root, "--state-dir", work / "index", "--profile", "app"]


def command(*args, cwd=root):
    proc = subprocess.run(args, capture_output=True, cwd=cwd, timeout=120)
    assert not proc.returncode, (args, proc.stderr, proc.stdout)
    return proc.stdout


def query(*args):
    return json.loads(command(*cli, *args))


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


report = dict(sources=sources)
for label, recipe in (("three", "main.prg\nmiddle.prg\nleaf.prg\n"),
                      ("homonyms", "main.prg\nmiddle.prg\nleaf.prg\nother.prg\n"),
                      ("one", "main.prg\nmiddle.prg\nchoice.hbc\n"),
                      ("two", "main.prg\nmiddle.prg\nchoice.hbc\n")):
    hbp.write_text(recipe)
    record = report[label] = dict(recipe=recipe)
    if label in ("one", "two"):
        leaf = "leaf.prg" if label == "one" else "other.prg"
        command(hbmk, "-quiet", "-run-", "-hblib", "-o"+label, leaf)
        config.write_text("libs=" + label + "\n")
        record.update(library=sha(root / ("lib"+label+".a")), hbc=config.read_text())
    if label != "homonyms":
        command(hbmk, "app.hbp", "-quiet", "-run-", "-L.", "-rebuild", "-oapp")
        record["executable"] = sha(root / "app")
    if label == "three":
        query("init", "--hbp", "app.hbp", "--hbmk2", hbmk, "--harbour-include", core / "include")
    else:
        assert query("call-relations", "--at", "middle.prg", "2", "15")["state"] == "stale"
    index = query("index" if label == "three" else "update", "--details")
    assert index["summary"]["accepted"] == recipe.count(".prg"), index
    with sqlite3.connect(next((work/"index").glob("*/index.sqlite"))) as db:
        rows = db.execute("SELECT g.provenance FROM generation g JOIN project_member m "
                          "ON g.id=m.generation WHERE m.snapshot=?", (index["snapshot"],))
        replay = [json.loads(r[0])["compiler_invocation"] for r in rows]
        assert len(replay) == recipe.count(".prg") and all(
            r["origin"] == "replay_validated" and r["status"] == 0 for r in replay)
        record.update(replayed=len(replay), plans=sorted({r["plan"] for r in replay}))
    for file, line, count in (("main.prg", "3", 1), ("middle.prg", "2", {"three":1, "homonyms":2}.get(label, 0))):
        row, = query("call-relations", "--at", file, line, "15")["rows"]
        assert not row["provider"] and not row["arguments"][0]["formal"] and not row["product_selection"]
        assert len(row["candidates"]) == count, row
        record[file] = {k:row[k] for k in ("id", "recipe", "candidates", "first_missing")}
assert report["one"]["executable"] != report["two"]["executable"]
print(json.dumps(report, indent=2))
