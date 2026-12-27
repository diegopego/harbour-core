"""Exercise release identity, revision controls and rollback in a private prefix."""
import json
from pathlib import Path
import subprocess
import sys

from replay_install import materialize

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]
BASE = "2b548e74ef31b72ecf3cf9e75e2be99e4becd8d1"
area = Path(sys.argv[1]).resolve()
prefix = area / "prefix"
app = area / "app"
app.mkdir()
unit = app / "main.prg"
unit.write_text("PROCEDURE Main()\n   RETURN\n")
launcher = prefix / "bin/hbci"


def git(*args):
    return subprocess.check_output(["git", "-C", app, "-c", "user.name=HBCI Fixture",
                                    "-c", "user.email=fixture@example.invalid", *args],
                                   text=True, timeout=10).strip()


def run(*args, error=None):
    result = subprocess.run(args, capture_output=True, text=True, timeout=180)
    if error:
        assert result.returncode and error in result.stderr, (args, result.stderr)
        return result.stderr.strip()
    assert result.returncode == 0, (args, result.stderr)
    return json.loads(result.stdout)


def cli(*args, root=app, **kwargs):
    return run(launcher, "--state-dir", area / "state", "--project", root, *args, **kwargs)


previous = area / "previous"
materialize(BASE, previous)

git("init", "-q", "-b", "original")
git("add", "main.prg")
git("commit", "-qm", "Original PRG")
original_project_revision = git("rev-parse", "HEAD")

install_args = ("install", "--prefix", prefix, "--compiler-source", CORE)
run(sys.executable, "-B", previous / "install.py", *install_args)
old = cli("version")
assert old["version"] == "0.4.0", old
run(sys.executable, "-B", TOOL / "install.py", *install_args)
new = cli("version")
assert new["version"] == "0.6.0" and new["observer_abi"] == 7, new
assert new["compiler_revision"] == old["compiler_revision"], new
cli("init", "--file", "main.prg")
assert cli("index")["summary"]["accepted"] == 1
git("switch", "-qc", "edited")
unit.write_text("PROCEDURE Main()\n   RETURN\n\nFUNCTION Added()\n   RETURN 41\n")
git("add", "main.prg")
git("commit", "-qm", "Edited PRG")
edited_project_revision = git("rev-parse", "HEAD")
assert cli("status")["state"] == "stale"
edited = cli("update")
assert edited["summary"]["collected"] == 1 and cli("functions", "--name", "Added")["observed"] == 1

# The Make policy exits before reading or executing the divergent recipe.
(app / "Makefile").write_text("all:\n\t@false\n")
objects = subprocess.check_output(["git", "-C", CORE, "rev-parse", "--path-format=absolute",
                                   "--git-path", "objects"], text=True).strip()
(app / ".git/objects/info/alternates").write_text(objects + "\n")
assert git("rev-parse", "--verify", new["compiler_revision"]) == new["compiler_revision"]
make_error = run(launcher, "--state-dir", area / "state", "--project", app,
                 "--profile", "make", "init", "--make", "core",
                 error="configuração Make diverge")
manifest = prefix / "lib/hbci/current/build/build.json"
clean = manifest.read_text()
try:
    manifest.write_text(json.dumps(json.loads(clean) | {"observer_abi": 999}))
    abi_error = cli("doctor", error="ABI do observador instalado incompatível")
finally:
    manifest.write_text(clean)

run(sys.executable, "-B", previous / "install.py", *install_args)
assert cli("version") == old
run(sys.executable, "-B", TOOL / "install.py", *install_args)
assert cli("version") == new
other = subprocess.check_output(["git", "-C", CORE, "rev-parse", "f363d963a7^"], text=True).strip()
changed = subprocess.check_output(["git", "-C", CORE, "diff", "--name-only",
                                  other, new["compiler_revision"], "--", "include", "src"], text=True).splitlines()
assert "include/hbapifs.h" in changed
print(json.dumps(dict(previous=old, current=new, comparison=dict(revision=other, changed=changed),
                      project_revisions=[original_project_revision, edited_project_revision],
                      edited=edited["summary"], make_rejection=make_error, abi_rejection=abi_error,
                      rollback=True), ensure_ascii=False, indent=2).replace(str(area), "$AREA"))
