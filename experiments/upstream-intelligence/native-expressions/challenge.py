"""Exercise installation under hidden lab, plus two consumer fault injections."""
from pathlib import Path
import json
import subprocess
import sys
from uuid import uuid4

area = Path(sys.argv[1])
core = Path(__file__).resolve().parents[3]
prefix = area / "current"
work = area / "challenge"
root = work / "src"
root.mkdir(parents=True)
unit = "task.prg"
profile = "one"
old, new, func = ["X" + uuid4().hex[:10] for _ in range(3)]
new += "Long"


def source(name):
    return (f"FUNCTION {func}( {name} )\n"
            f"   // {old} Chr( 11 )\n"
            f"   RETURN Chr( 65 ) + Chr( {name} ) + Chr( 65 )\n").encode()


def cli(*args, inject=None):
    mount = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
             "--tmpfs", core / "experiments", "--tmpfs", "/tmp", "--ro-bind", prefix, prefix,
             "--bind", work, work, "--setenv", "TMPDIR", "/tmp"]
    if inject:
        module = (prefix / "lib/hbci/current/preview.py").resolve()
        code = module.read_text()
        anchor = "        runs.append(receipt)"
        assert code.count(anchor) == 1
        mutation = area / "counterexample.py"
        mutation.write_text(code.replace(anchor, f'''        if stage == "{inject}":
            step = next(s for row in data["evidence"]["expression_origins"].values()
                        for s in row["steps"] if s["literal"] == "41")
            step["literal"] = "42"
''' + anchor))
        mount += ["--ro-bind", mutation, module]
    result = subprocess.run([*mount, prefix / "bin/hbci", "--project", root, "--state-dir", work / "state",
                             "--profile", profile, *args], capture_output=True, cwd=work)
    assert result.returncode in (0, 3), result.stderr
    return json.loads(result.stdout)


(root / unit).write_bytes(source(old))
cli("init", "--file", unit, "--mode", "0")
assert cli("index")["summary"]["accepted"] == 1
ask = ("rename-preview", "--at", unit, "1", str(source(old).index(old.encode()) + 1), "--to", new)
reply = cli(*ask)
assert reply["decision"] == "preview", reply
target = area / unit
target.write_bytes(source(old))
subprocess.run(["git", "apply", "-"], cwd=area, input=reply["diff"].encode(), check=True)
assert target.read_bytes() == source(new) and (root / unit).read_bytes() == source(old)
report = dict(source=source(old).decode(), reply=reply)
for stage in ("candidate", "neutral"):
    answer = cli(*ask, inject=stage)
    assert "diff" not in answer and "changes" not in answer and "transitions" in answer["reason"], answer
    report[stage] = answer

profile = "two"
(root / "shared.ch").write_bytes(source(old))
for f in ("left.prg", "right.prg"):
    (root / f).write_text('#include "shared.ch"\n')
cli("init", "--mode", "0", "--file", "left.prg", "--file", "right.prg")
assert cli("index")["summary"]["accepted"] == 2
reply = cli("expression-origin", "--at", "shared.ch", "3", "11")
assert reply["resolution"] == "ambiguous" and len({r["unit"] for r in reply["rows"]}) == 2, reply
report["ambiguous"] = reply
print(json.dumps(report, ensure_ascii=False))
