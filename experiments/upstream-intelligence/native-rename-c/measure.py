"""Direct profiles only. Freeze the full symbol denominator before comparing."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import oracle

root = Path(__file__).resolve().parents[3]
prefix, area = map(Path, sys.argv[1:3])
baseline = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else None
report = {}
for stem in ("savebuff", "alert", "adir", "readkey"):
    unit = f"src/rtl/{stem}.prg"
    original = (root / unit).read_bytes()

    def cli(*args):
        proc = subprocess.run([prefix / "bin/hbci", "--project", root, "--state-dir", area,
                               "--profile", stem, *args], capture_output=True, timeout=120)
        assert proc.returncode in (0, 3), proc.stderr
        return json.loads(proc.stdout)

    cli("init", "--file", unit, "-I", root / "include", "--mode", "0", "--replace")
    assert cli("index")["summary"]["accepted"] == 1
    symbols = cli("symbols", "--unit", unit)
    assert symbols["observed"] == len(symbols["rows"])
    rows = []
    for row in symbols["rows"]:
        if row["kind"] not in ("LOCAL", "PARAMETER"):
            continue
        line, col, start, end = row["site"][1:]
        at = ["--at", unit, str(line), str(col)]
        checked = cli("declared-type", *at)
        assert checked["profile"] == stem and checked["resolution"] in ("explicit", "absent")
        assert checked["rows"][0]["id"] == row["id"]
        dest = {("alert", 28, 37): "cNormal", ("adir", 52, 10): "nEntries"}.get(
            (stem, line, col), "ProposedVariable")
        reply = cli("rename-preview", *at, "--to", dest)
        site = [line, col, start, end, row["name"], row["kind"], dest]
        if reply["decision"] == "preview":
            assert baseline
            oracle.check(area, unit, original, site, reply)
            result = dict(edits=len(reply["changes"]), ms=reply["ms"], pp=len(reply["expansions"]),
                          runs_ms=[r["ms"] for r in reply["runs"]])
            if not rows:
                (area / (stem+".json")).write_text(json.dumps(reply, ensure_ascii=False))
        else:
            assert reply["reason"] and "diff" not in reply and "changes" not in reply
            result = dict(reason=reply["reason"])
        rows.append(dict(site=site, **result))
    assert original == (root / unit).read_bytes()
    report[stem] = dict(sha256=hashlib.sha256(original).hexdigest(), rows=rows)
    if baseline:
        assert baseline[stem]["sha256"] == report[stem]["sha256"]
        assert [r["site"] for r in rows] == [r["site"] for r in baseline[stem]["rows"]]
    print(stem, len(rows), rows[0], file=sys.stderr)
print(json.dumps(report, ensure_ascii=False, indent=2))
