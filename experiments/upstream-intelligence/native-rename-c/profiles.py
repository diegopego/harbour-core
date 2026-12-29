"""Revisit the original configurations independently of the gc0 denominator."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[3]
area = Path(sys.argv[1])
for version in ("base", "current"):
    for profile, mode, units, sites in (
        ("alert", 3, ["alert"], [("alert",30,10,"ProposedVariable")]),
        ("adir", 3, ["adir"], [("adir",51,10,"ProposedVariable")]),
        ("rtl11", 0, ["alert","adir","achoice"], [("alert",28,37,"cNormal"),("adir",52,10,"nEntries")])):
        def cli(*args):
            p = subprocess.run([area / version / "bin/hbci", "--project", root, "--state-dir",
                                area / ("profiles-"+version), "--profile", profile, *args],
                               capture_output=True, timeout=120)
            assert p.returncode in (0, 3), p.stderr
            return json.loads(p.stdout)

        files = [f"src/rtl/{unit}.prg" for unit in units]
        originals = [(root / f).read_bytes() for f in files]
        cli("init", "--mode", str(mode), "-I", root / "include", "--replace",
            *(s for f in files for s in ("--file", f)))
        assert cli("index")["summary"]["accepted"] == len(files)
        for unit, line, column, new in sites:
            at = ["--at", f"src/rtl/{unit}.prg", str(line), str(column)]
            declaration = cli("declared-type", *at)
            row, = declaration["rows"]
            assert declaration["profile"] == profile and row["site"][1:3] == [line, column]
            assert row["kind"] in ("PARAMETER", "LOCAL")
            reply = cli("rename-preview", *at, "--to", new)
            if reply["decision"] == "preview":
                assert version == "current" and profile == "adir"
                from oracle import check
                check(area / "profiles-apply", at[1], originals[0], [*row["site"][1:], None, None, new], reply)
            else:
                assert reply["reason"] and "diff" not in reply and "changes" not in reply
            print(json.dumps(dict(version=version, profile=profile, mode=mode, name=row["name"],
                                  kind=row["kind"], site=row["site"], dest=new, decision=reply["decision"],
                                  reason=reply.get("reason"), changes=len(reply.get("changes", []))),
                             ensure_ascii=False))
        assert originals == [(root / f).read_bytes() for f in files]
