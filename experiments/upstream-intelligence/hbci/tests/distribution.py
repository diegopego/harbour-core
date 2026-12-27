"""Install a local bundle through its own entry point in isolated prefixes."""
import json
from pathlib import Path
import subprocess
import sys

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]
area, producer = (Path(arg).resolve() for arg in sys.argv[1:3])
previous = Path(sys.argv[3]).resolve()
area.mkdir()
bundle = area / "bundle"
alternate = area / "same-bundle"
older = area / "older-bundle"
prefixes = [area / "prefix-one", area / "prefix with spaces"]


def run(*args, error=None):
    result = subprocess.run(args, cwd=area, capture_output=True, text=True, timeout=180)
    if error:
        assert result.returncode and error in result.stderr, (args, result.stderr)
        return result.stderr.strip()
    assert result.returncode == 0, (args, result.stderr)
    return json.loads(result.stdout)


for target in (bundle, alternate):
    run(sys.executable, "-B", TOOL / "install.py", "bundle", "--prefix", producer,
        "--compiler-source", CORE, "--bundle", target)
run(sys.executable, "-B", TOOL / "install.py", "bundle", "--prefix", previous,
    "--compiler-source", CORE, "--bundle", older)

inventory = json.loads((bundle / "bundle.json").read_text())
assert (alternate / "bundle.json").read_bytes() == (bundle / "bundle.json").read_bytes()


def setup(prefix, *args, **kwargs):
    return run(sys.executable, "-B", bundle / "install.py", *args, "--prefix", prefix, **kwargs)


collision = prefixes[0] / "bin/hbci"
collision.parent.mkdir(parents=True)
collision.write_text("unrelated")
collision_error = setup(prefixes[0], "install", "--bundle", bundle, error="outra instalação")
assert collision.read_text() == "unrelated"
collision.unlink()
compiler = bundle / "hbci_runtime/build/observed/harbour"
held = compiler.with_suffix(".missing")
compiler.rename(held)
try:
    missing_error = setup(prefixes[0], "install", "--bundle", bundle, error="diverge do manifesto")
finally:
    held.rename(compiler)

app = area / "app"
app.mkdir()
unit = app / "main.prg"
records = []
for i, prefix in enumerate(prefixes):
    unit.write_text('PROCEDURE Main()\n   ? "initial"\n   RETURN\n')
    state = area / f"state-{i}"

    def cli(*args, **kwargs):
        return run(prefix / "bin/hbci", "--state-dir", state, "--project", app, *args, **kwargs)

    old = setup(prefix, "install", "--bundle", older)
    assert cli("version")["release"] == old["release"]
    info = setup(prefix, "install", "--bundle", bundle)
    assert info["release"] != old["release"], info
    assert setup(prefix, "install", "--bundle", bundle)["reused"]
    assert cli("doctor")["bundle_origin"] == inventory["release"]
    cli("init", "--file", "main.prg")
    assert cli("index")["summary"]["accepted"] == 1
    fixture = prefix / "lib/hbci/current/fixtures/runtime/main.prg"
    original = fixture.read_bytes()
    try:
        fixture.write_bytes(original + b"\n")
        tampered = cli("observe-runtime", "--allow-fixtures", error="fixture de runtime diverge")
    finally:
        fixture.write_bytes(original)
    unit.write_text('PROCEDURE Main()\n   ? "edited"\n   RETURN\n\nFUNCTION Edited()\n   RETURN 1\n')
    assert cli("update")["summary"]["collected"] == 1
    assert cli("functions", "--name", "Edited")["observed"] == 1
    assert cli("doctor", "--integrity")["database"]["integrity"] == ["ok"]
    launcher = prefix / "bin/hbci"
    assert setup(prefix, "uninstall")["removed"] and not launcher.exists()
    assert unit.is_file() and list(state.glob("*/index.sqlite"))
    records.append(dict(previous=old["release"], installation=info, fixture_rejection=tampered,
                        index_preserved=True))

print(json.dumps(dict(prefixes=records, collision=collision_error, missing_artifact=missing_error,
                      repeatable_manifest=True, inventory=inventory), indent=2).replace(str(area), "$AREA"))
