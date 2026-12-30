"""Run the Marco 20 operational oracle against the permanent installer."""
from collections import Counter
from contextlib import closing
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

TOOL = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, "-B", TOOL / "authority_check.py"], check=True, stdout=sys.stderr)
OLD = TOOL.parent / "20-operational-tooling"
spec = importlib.util.spec_from_file_location("operational", OLD / "tests/test_operational.py")
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


class Sources:
    def __truediv__(self, path):
        return (TOOL if path == "install.py" else OLD) / path


oracle.LAB = Sources()
area = Path(sys.argv[1]).resolve()
original = oracle.run
identity, measurements = {}, {}


def run(args, *extra, **kwargs):
    if "uninstall" in args and not measurements:
        for path in (area / "state").glob("*/index.sqlite"):
            with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as db:
                views = {row[0] for row in db.execute("SELECT view FROM project_head")}
                if "core" not in views:
                    continue
                counts = Counter()
                for (value,) in db.execute("SELECT provenance FROM generation"):
                    counts.update(json.loads(value)["counts"])
                measurements.update(generations=db.execute("SELECT count(*) FROM generation").fetchone()[0],
                                    events=sum(counts.values()), counts=dict(counts))
    result = original(args, *extra, **kwargs)
    if "install" in args and not identity:
        build = area / "prefix/lib/hbci/current/build/build.json"
        identity.update(installation=json.loads(result.stdout), build=json.loads(build.read_text()))
    return result


oracle.run = run
result = oracle.scenario(area, True) | dict(identity=identity, measurements=measurements)
print(json.dumps(result, ensure_ascii=False).replace(str(area), "$AREA")
      .replace(str(TOOL.parents[2]), "$CORE"))
