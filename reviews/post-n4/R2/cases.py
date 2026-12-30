"""R2. Run with python3 -B from repository root, passing the private N4 prefix."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
policy = Path("experiments/upstream-intelligence/76-80-diagnostics/policy.py").resolve()
cli = Path(sys.argv[1]).resolve() / "bin/hbci"
with tempfile.TemporaryDirectory(dir="/tmp") as temp:
    root = Path(temp) / "project"
    root.mkdir()
    state = Path(temp) / "state"
    unit = root / "a.prg"
    original = (here / unit.name).read_text()
    unit.write_text(original)

    def ask(*args, profile="normal", code=0):
        proc = subprocess.run([cli, "--state-dir", state, "--project", root,
                               "--profile", profile, *args], capture_output=True)
        assert proc.returncode == code, (args, proc.stderr)
        return json.loads(proc.stderr if code else proc.stdout)

    for profile, flags in [("normal", []), ("alt", ["-D", "ALT"])]:
        ask("init", "--file", unit.name, "-I", Path("include").resolve(), *flags, profile=profile)
        assert ask("index", profile=profile)["summary"]["accepted"] == 1
        for q in ["classes", "captures", "effects --name RunR", "dispatch --name Result"]:
            page = ask(*q.split(), profile=profile)
            print(profile, q, page["observed"], page.get("gaps"))

    dispatch = ["dispatch", "--name", "Result"]
    page = ask(*dispatch)
    for q in [dispatch, ["functions"], ["messages", "--name", "Result"]]:
        full = ask(*q)
        rows, offset = [], 0
        while offset is not None:
            part = ask(*q, "--limit", "1", "--offset", str(offset),
                       "--expect-snapshot", str(full["snapshot"]))
            assert part["observed"] == full["observed"]
            rows.extend(part["rows"])
            offset = part["next_offset"]
            assert len(rows) <= full["observed"]
        assert rows == full["rows"]
        print(q, len(rows))

    # Artificial records to test the join only. No VM or binary produced these.
    scope = dict(version=1, kind="vm", thread="ST", session="a"*32, artifact="b"*64,
                 inputs={unit.name: sha256(unit.read_bytes()).hexdigest()},
                 binding=page["entry"]["binding"])
    events = [["link", {"symbol":"P"}], ["class", 1, "PARENTR"], ["class", 2, "CHILDR"],
              ["register", 1, "Result", "P"], ["site", 10, 3],
              ["select", 5, "CHILDR", "RESULT", 1, 4, "PARENTR", 1, "P", "PARENTR", 15],
              ["body", 5, "PARENTR", "unverified", 3, 0, 3]]
    path = Path(temp) / "artificial.json"

    def attach(records):
        raw = json.dumps(dict(scope=scope, count=len(records), events=[
            dict(scope=scope, seq=k, data=e) for k, e in enumerate(records, 1)])).encode()
        path.write_bytes(raw)
        return [*dispatch, "--evidence", sha256(raw).hexdigest()+"@"+str(path)]

    args = attach(events)
    print("synthetic", ask(*args)["rows"][-1])
    print(ask(*args, profile="alt", code=3))
    print(ask(*attach(events[:-1]), code=3))

    settings = Path(temp) / "rule.json"

    def baseline():
        audit = ask("audit", "--unit", unit.name, "--name", "WriteR")
        digest = sha256(json.dumps(audit, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        settings.write_text(json.dumps([dict(project=str(root), profile="normal", level="block",
                                             unit=unit.name, name="WriteR",
                                             baseline=dict(audit=audit, digest=digest))]))

    def change(text):
        unit.write_text(text)
        assert ask("update")["summary"]["accepted"] == 1

    def check(text):
        rule = json.loads(settings.read_text())
        change(text)
        for strict in (False, True):
            rule[0]["require_coverage"] = strict
            settings.write_text(json.dumps(rule))
            proc = subprocess.run([sys.executable, "-B", policy, settings, root, "normal", state,
                                   "--cli", cli], capture_output=True)
            result = json.loads(proc.stdout)
            delta = result["migration"]
            print(proc.returncode, result["audit"]["observed"], result["certification"],
                  [c["status"] for c in delta["changes"]], len(delta["unconfirmed"]), delta["invalid"])

    baseline()
    check(original.replace("WriteR(@v)", "WriteR( @v )"))
    check(original.replace("   LOCAL b := {|| WriteR(@v)}\n", "").replace("   Eval(b)\n", "") +
          "FUNCTION NewR()\n   LOCAL v := 12\n   LOCAL b := {|| WriteR(@v)}\n   RETURN Eval(b)\n")
    print(ask("functions", "--offset", "1", "--expect-snapshot", str(page["snapshot"]), code=3))
    ab = "FUNCTION A()\n   RETURN WriteR(1)\nFUNCTION B()\n   RETURN WriteR(2)\n"
    change(ab)
    baseline()
    check(ab.replace("B()", "C()"))
