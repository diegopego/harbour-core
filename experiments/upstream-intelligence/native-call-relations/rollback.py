"""Keep the ABI 14 index while switching a private prefix twice."""
import json
from pathlib import Path
import subprocess
import sys

lab = Path(__file__).resolve().parent
core = lab.parents[2]
h = lab.parent / "hbci"
sys.path.insert(0, str(h/"tests"))
from replay_install import materialize

t = Path(sys.argv[1])
old = t/"rollback-package"
materialize("b77765113f7c5b03992778fe8b353a734fb3b2a9", old)
prefix = t/"rollback-prefix"


def run(*args):
    return json.loads(subprocess.check_output(args, cwd=core))


def install(folder):
    return run(sys.executable, "-B", folder/"install.py", "install", "--prefix", prefix,
               "--compiler-source", core)


def cli(*args):
    return run(prefix/"bin/hbci", "--project", lab/"fixtures", "--state-dir", t/"rollback-state",
               "--profile", "one", *args)


a = install(old)
cli("init", "--file", "main.prg", "--mode", "0")
cli("index")
at = ["--at","main.prg","3","15"]
original = cli("expression-origin", *at)
assert original["rows"][0]["transport"] == 14
b = install(h)
assert a["release"] != b["release"]
assert cli("call-relations", *at)["state"] == "stale"
c = install(old)
assert c["reused"] and c["release"] == a["release"]
assert original == cli("expression-origin", *at)
print(json.dumps(dict(releases=[i["release"] for i in (a,b,c)], stale=True, restored=True)))
