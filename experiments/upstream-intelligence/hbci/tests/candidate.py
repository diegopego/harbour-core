"""Release-candidate smoke test in a reserved project family and isolated state."""
import json
from pathlib import Path
import subprocess
import sys

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]
area, producer = (Path(arg).absolute() for arg in sys.argv[1:3])
area.mkdir()
bundle = area / "candidate-bundle"
prefix = area / "candidate-prefix"
project = CORE / "extras/httpsrv"
unit = "_cookie.prg"


def run(*args, error=None):
    result = subprocess.run(args, cwd=area, capture_output=True, text=True, timeout=180)
    if error:
        assert result.returncode and error in result.stderr, (args, result.stderr)
        return json.loads(result.stderr)
    assert result.returncode == 0, (args, result.stderr)
    return json.loads(result.stdout)


def cli(*args, **kwargs):
    return run(prefix / "bin/hbci", "--state-dir", area / "state", "--project", project, *args, **kwargs)


manifest = run(sys.executable, "-B", TOOL / "install.py", "bundle", "--prefix", producer.parent.parent,
               "--compiler-source", CORE, "--bundle", bundle)
run(sys.executable, "-B", bundle / "install.py", "install", "--prefix", prefix, "--bundle", bundle)
identity = cli("version")
assert cli("doctor")["bundle_origin"] == manifest["release"]
cli("init", "--file", unit, "-I", str(bundle / "include"))
first = cli("index", "--details")
assert first["summary"]["accepted"] == 1, first
catalog = cli("classes", "--name", "GetCookie")
method, = catalog["rows"]
assert method["class_name"] == "uhttpd_Cookie" and method["implementation_line"] == 169, method
reopened = cli("status")
assert reopened["state"] == "current" and reopened["snapshot"] == first["snapshot"]
update = cli("update")
assert update["snapshot"] == first["snapshot"] and update["summary"]["reused"] == 1
db, = (area / "state").glob("*/index.sqlite")
sentinel = db.parent / "bridge-unrelated/sentinel"
sentinel.parent.mkdir()
sentinel.write_text("keep")
# This database was created solely for the destructive recovery test.
db.write_bytes(b"corrupt candidate fixture")
refusal = cli("doctor", "--integrity", error="sqlite")
recovered = cli("rebuild", "--replace-index")
assert recovered["summary"]["coletada"] == 1 and sentinel.read_text() == "keep"
diagnostics = cli("doctor", "--integrity")["database"]
assert diagnostics == {"integrity": ["ok"], "foreign_keys": []}
again, = cli("classes", "--name", "GetCookie")["rows"]
assert (again["class_name"], again["implementation_line"]) == (method["class_name"], method["implementation_line"])
guard = cli("observe-runtime", error="--allow-fixtures")
run(sys.executable, "-B", bundle / "install.py", "uninstall", "--prefix", prefix)
assert not (prefix / "bin/hbci").exists() and db.is_file()
print(json.dumps(dict(manifest=manifest, identity=identity, profile="extras/httpsrv/_cookie.prg",
                      first_attempt=first, class_result=method, reopened=reopened["state"],
                      update=update["summary"], corrupt_refusal=refusal, recovery=recovered,
                      integrity=diagnostics, sentinel_preserved=True, dynamic_guard=guard,
                      uninstall_preserved_index=True), ensure_ascii=False, indent=2)
      .replace(str(area.parent), "$AREA").replace(str(CORE), "$CORE"))
