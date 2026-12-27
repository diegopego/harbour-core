"""Verify that an ABI 8 snapshot survives an ABI 9 installation and update."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

area, core = map(Path, sys.argv[1:])
lab = Path(__file__).parent
tool = lab.parent / "hbci"
prefix, root = area / "prefix", area / "app"
root.mkdir()
files = ("main.prg", "middle.prg", "leaf.prg")
for file in files:
    shutil.copyfile(lab / "fixtures" / file, root / file)


def run(*args):
    return subprocess.run(args, capture_output=True, check=True, timeout=180).stdout


def cli(*args):
    return json.loads(run(prefix / "bin/hbci", "--project", root, "--state-dir", area / "state",
                          "--profile", "app", *args))


run(sys.executable, "-B", tool / "tests/replay_install.py", "8070bb342c7297df4cbe6066db7aef5ca5672f0d",
    area / "source", prefix)
assert cli("version")["observer_abi"] == 8
cli("init", *(part for file in files for part in ("--file", file)))
original = cli("index")
snapshot = str(original["snapshot"])
calls = ("call-graph", "--name", "Main", "--direction", "callees", "--details")
before = cli(*calls)
run(sys.executable, "-B", tool / "install.py", "install", "--prefix", prefix, "--compiler-source", core)
assert cli("version")["observer_abi"] == 9
assert cli("value-flow", "--name", "Main")["state"] == "stale"
historical = cli("value-flow", "--name", "Main", "--snapshot", snapshot)
after = cli(*calls, "--snapshot", snapshot)
assert before["rows"] == after["rows"]
assert historical["state"] == "historical"
gap = historical["gaps"][0]["first_missing"]
assert gap == "final_instructions_unavailable"
updated = cli("update")
current = cli("value-flow", "--name", "Main")
assert current["state"] == "current" and current["observed"] > 0
print(json.dumps(dict(historical_snapshot=historical["snapshot"], historical_call_relationships=after["observed"],
                      historical_gap=gap, upgraded_snapshot=current["snapshot"],
                      upgraded_nodes=current["observed"], updated=updated["summary"]), indent=2))
