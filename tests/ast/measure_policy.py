"""Compare two -kn builds on the same set of separately compilable project files."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
previous, current = (Path(p).resolve(strict=True) for p in sys.argv[1:])
paths = subprocess.check_output(["git", "ls-files", "-z", "src/*.prg", "utils/*.prg",
                                 "contrib/*.prg"], cwd=root).decode().split("\0")
excluded = {"test", "tests", "sample", "samples", "example", "examples"}
files = [root / p for p in paths if p and excluded.isdisjoint(Path(p).parts)]


def compile_file(compiler, path, *options):
    return subprocess.run([compiler, path.name, "-n", "-m", "-q0", "-w0", "-gh",
                           "-o" + str(target), "-i" + str(root / "include"), *options],
                          cwd=path.parent, capture_output=True, timeout=20)


rows = []
with tempfile.TemporaryDirectory(dir=root / "tests/ast") as tmp:
    target = Path(tmp) / "probe.hrb"
    for path in files:
        if compile_file(current, path).returncode:
            rows.append({"file": str(path.relative_to(root)), "result": "excluded"})
            continue
        old = compile_file(previous, path, "-kn")
        new = compile_file(current, path, "-kn")
        if old.returncode and not new.returncode:
            raise RuntimeError(("restriction lost", path))
        rows.append(dict(file=str(path.relative_to(root)),
                         result="previous" if old.returncode else "additional" if new.returncode else "accepted",
                         evalDiagnostic=b"'EVAL'" in (new.stderr + new.stdout).upper()))
print(json.dumps(dict(counts=Counter(r["result"] for r in rows),
                      evalModules=sum(r.get("evalDiagnostic", False) for r in rows), rows=rows), indent=2))
