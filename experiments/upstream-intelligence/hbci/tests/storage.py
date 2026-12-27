"""Measure the installed CLI across identical revisions in independent states."""
import hashlib
import io
import json
from pathlib import Path
import pstats
import statistics
import subprocess
import sys
from time import perf_counter

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]
area, launcher = (Path(value).resolve() for value in sys.argv[1:3])
area.mkdir()
state = area / "state"
app = area / "app"
app.mkdir()
header = app / "values.ch"
header.write_text("#define VALUE 1\n")
for i in range(12):
    body = "   n += Shared( VALUE )\n" * (100 if i == 0 else 8)
    (app / f"caller{i}.prg").write_text(
        f'#include "values.ch"\nFUNCTION Caller{i}()\n   LOCAL n := 0\n{body}   RETURN n\n')
(app / "shared.prg").write_text("FUNCTION Shared( n )\n   RETURN n\n")
usage = area / "rss.txt"
samples = {}


def cli(*args, root=app, profile="default", sample=None, profiling=False):
    command = [launcher, "--state-dir", state, "--project", root, "--profile", profile, *args]
    if profiling:
        run = launcher.resolve()
        command = [sys.executable, "-B", "-m", "cProfile", "-o", area / "cold.prof",
                   run.parent / "cli.py", *command[1:]]
    start = perf_counter()
    result = subprocess.run(["/usr/bin/time", "-o", usage, "-f", "%M", *command],
                            capture_output=True, timeout=180)
    elapsed = (perf_counter() - start) * 1000
    assert result.returncode == 0, result.stderr.decode()
    if sample:
        samples.setdefault(sample, []).append((elapsed, int(usage.read_text()), len(result.stdout)))
    return json.loads(result.stdout)


cli("init", "--dir", ".")
cold = cli("index", sample="fixture_cold")
assert cold["summary"]["collected"] == 13
cli("update", profiling=True)
for _ in range(10):
    assert cli("update", sample="fixture_warm")["summary"]["reused"] == 13
    assert cli("callers", "--name", "Shared", "--limit", "20", sample="callers")["observed"] == 188

revisions = []
for i in range(2, 8):
    header.write_text(f"#define VALUE {i}\n")
    answer = cli("update", sample="header_revalidation")
    assert answer["summary"]["collected"] == 12 and answer["summary"]["reused"] == 1
    revisions.append(answer["snapshot"])
    for _ in range(4):
        cli("update", sample="fixture_warm")

profiles = {
    "core": "src/rtl/getlist.prg",
    "library": "contrib/hbnf/aavg.prg",
    "utility": "utils/hbtest/hbtest.prg",
}
for profile, source in profiles.items():
    cli("init", "--file", source, "-I", "include", root=CORE, profile=profile)
    assert cli("index", root=CORE, profile=profile,
               sample=f"{profile}_cold")["summary"]["accepted"] == 1
    for _ in range(3):
        cli("update", root=CORE, profile=profile, sample=f"{profile}_warm")

db = next(path for path in state.glob("*/index.sqlite") if (path.parent / "runs/1").exists()
          and path.parent.joinpath("project.json").read_text().find(str(app)) >= 0)
size = db.stat().st_size
rows = []
for offset in range(0, 188, 20):
    page = cli("callers", "--name", "Shared", "--limit", "20", "--offset", str(offset))
    rows.extend((row["site"][0].removeprefix(str(app)), *row["site"][1:], row["state"])
                for row in page["rows"])
assert len(rows) == len(set(rows)) == 188
historical = cli("callers", "--name", "Shared", "--snapshot", str(revisions[-2]), "--limit", "1")
assert historical["state"] == "historical" and historical["observed"] == 188
sentinels = [db.parent / "runs/999999/sentinel", db.parent / "bridge-unrelated/sentinel"]
for path in sentinels:
    path.parent.mkdir()
    path.write_text("keep")
pruned = cli("prune", "--keep", "2")
check = cli("doctor", "--integrity")["database"]
assert check == {"integrity": ["ok"], "foreign_keys": []}
retained = [path.exists() for path in sentinels]
if "--require-sentinels" in sys.argv:
    assert all(retained), retained


def summary(values):
    times = sorted(row[0] for row in values)
    return dict(n=len(times), p50_ms=round(statistics.median(times), 2),
                p95_ms=round(times[(95 * len(times) + 99) // 100 - 1], 2) if len(times) >= 10 else None,
                peak_rss_kib=max(row[1] for row in values), max_reply_bytes=max(row[2] for row in values))


profile = io.StringIO()
pstats.Stats(str(area / "cold.prof"), stream=profile).strip_dirs().sort_stats("cumulative").print_stats(18)
print(json.dumps(dict(measurements={key: summary(value) for key, value in samples.items()},
                      projection=hashlib.sha256(json.dumps(rows).encode()).hexdigest(),
                      before_prune_bytes=size, after_prune_bytes=pruned["index_bytes"],
                      retention=pruned, history=historical["state"], integrity=check, sentinels=retained,
                      warm_profile=profile.getvalue()), indent=2).replace(str(area), "$AREA"))
