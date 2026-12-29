"""Keep the original N2B assertions and additionally apply all successful diffs with git."""
from pathlib import Path
import subprocess
import sys

lab = Path(__file__).resolve().parent.parent / "native-rename-b"


def apply_diff(folder, file, body, reply, expected):
    target = folder / file
    folder.mkdir(exist_ok=True)
    target.write_bytes(body)
    subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=folder, check=True,
                   input=reply["diff"].encode())
    assert target.read_bytes() == expected


def exercise(script, additions):
    path = lab / script
    code = path.read_text()
    for anchor, extra in additions:
        assert code.count(anchor) == 1
        code = code.replace(anchor, anchor + "\n" + extra)
    exec(compile(code, str(path), "exec"), dict(__file__=str(path), apply_diff=apply_diff))


exercise("acceptance.py", [
    ("assert target.read_bytes() == expected",
     "        apply_diff(area/'apply-b', source.name, body, reply, expected)"),
    ('assert answer["decision"] == "preview" and len(answer["changes"]) == 1',
     "        apply_diff(area/'apply-b', source.name, source.read_bytes(), answer, "
     "source.read_bytes().replace(a.encode(), longer.encode()))"),
    ('assert enum["decision"] == "preview" and len(enum["changes"]) == 2, enum',
     "apply_diff(area/'apply-b', source.name, source.read_bytes(), enum, "
     "source.read_bytes().replace(a.encode(), longer.encode()))")])
exercise("paths.py", [
    ('if label in ("do", "argument"):',
     '''        assert reply["decision"] == "preview"
        apply_diff(area/'apply-b', source.name, source.read_bytes(), reply,
                   source.read_bytes().replace(b"payload", b"ProposedArgument"))''')])
