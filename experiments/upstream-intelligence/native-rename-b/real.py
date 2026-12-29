"""Measure reach without changing, linking or running either Core program."""
from pathlib import Path
import json
import subprocess
import sys

root = Path(__file__).resolve().parents[3]
area = Path(sys.argv[1])
for unit in ("src/rtl/alert.prg", "src/rtl/adir.prg"):
    before = (root / unit).read_bytes()

    def run(*args):
        p = subprocess.run([area / "current/bin/hbci", "--project", root, "--state-dir", area / "real",
                            "--profile", Path(unit).stem, *args], capture_output=True, timeout=120)
        assert p.returncode in (0, 3), p.stderr
        return json.loads(p.stdout)

    run("init", "--file", unit, "-I", root / "include", "--replace")
    counts = run("index")["summary"]
    assert counts["accepted"] == 1
    row = next(item for item in run("symbols", "--unit", unit)["rows"] if item["kind"] == "LOCAL")
    reply = run("rename-preview", "--id", row["id"], "--to", "ProposedVariable")
    assert before == (root / unit).read_bytes()
    assert reply["decision"] == "preview" or (reply.get("reason") and "diff" not in reply)
    print(json.dumps(dict(unit=unit, counts=counts, site=row["site"], response=reply), ensure_ascii=False))
