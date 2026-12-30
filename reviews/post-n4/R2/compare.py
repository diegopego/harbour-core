"""Compare disposable, separately installed releases. Only the three R2 sources are indexed."""
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
projection = [
    "d.file,d.line,d.column_number,d.name,d.category,d.owner from declaration d",
    "r.file,r.line,r.column_number,d.name,r.access,d.file,d.line,d.column_number "
    "from reference r join declaration d using(generation,identity)",
    "d.file,d.line,d.column_number,d.name,c.slot,c.emitted_slot from capture c "
    "join declaration d on d.generation=c.generation and d.identity=c.target",
]


def compare(prefix, folder, root):
    unit = root.name
    state = folder / unit
    cli = [prefix / "bin/hbci", "--project", root, "--profile", "normal", "--state-dir", state]

    def ask(*args):
        return json.loads(subprocess.check_output([*cli, *args]))

    ask("init", "--file", unit, "-I", Path("include").resolve(), "--mode", "0")
    result = ask("index", "--details")
    assert result["summary"]["accepted"] == 1, result["units"]
    with sqlite3.connect(next(state.glob("*/index.sqlite"))) as db:
        facts = [sorted(db.execute("select "+q).fetchall()) for q in projection]
    print(unit, list(map(len, facts)), end=" ")
    if unit == "loop.prg":
        print([(r[1], r[2], r[4]) for r in facts[1]])
    elif unit == "m.prg":
        page = ask("classes", "--name", "GetReadVar", "--details")
        print([(r["class_name"], r["implementation_line"]) for r in page["rows"]], page.get("gaps"))
    else:
        for action in ["classes", "effects --name RunR", "value-flow --name RunR",
                       "dispatch --name Result"]:
            page = ask(*action.split())
            print(action, page["observed"], end=" ")
        print()
    return facts


with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
    roots = []
    for unit in ("loop.prg", "m.prg", "a.prg"):
        root = Path(tmp) / unit
        root.mkdir()
        shutil.copyfile(here / unit, root / unit)
        roots.append(root)
    first = None
    for index, arg in enumerate(sys.argv[1:]):
        prefix = Path(arg).resolve()
        version = json.loads(subprocess.check_output([prefix / "bin/hbci", "version"]))
        print(version["release"], version["observer_abi"])
        results = [compare(prefix, Path(tmp) / str(index), root) for root in roots]
        if first is None:
            first = results
        print("same projection", [a == b for a, b in zip(first, results)])
