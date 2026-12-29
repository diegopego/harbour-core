"""Replay accepted changes and publish candidate hashes and site-level byte evidence."""
from pathlib import Path
import json
import subprocess
import sys

area = Path(sys.argv[1])
root = Path(__file__).resolve().parents[3]
before, after = [json.loads((area / f"{moment}.json").read_text()) for moment in ("before", "after")]
for stem, file in after.items():
    unit = f"src/rtl/{stem}.prg"
    source = (root / unit).read_bytes()
    cli = [area / "current/bin/hbci", "--project", root, "--state-dir", area / "state14", "--profile", stem]
    for old, row in zip(before[stem]["rows"], file["rows"], strict=True):
        assert old["site"] == row["site"] and row.get("edits")
        assert old.get("edits", row["edits"]) == row["edits"]
        line, col, start, end, name, kind, dest = row["site"]
        reply = json.loads(subprocess.check_output([*cli, "rename-preview", "--at", unit, str(line),
                                                    str(col), "--to", dest]))
        assert len(reply["changes"]) == row["edits"]
        folder = area / "audit"
        target = folder / unit
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source)
        subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=folder,
                       input=reply["diff"].encode(), check=True)
        from hashlib import sha256
        assert sha256(target.read_bytes()).hexdigest() == reply["runs"][2]["input"]
        assert reply["runs"][0]["input"] == file["sha256"]
        sites = {tuple(r["interval"]): r["fact"] for r in reply["evidence"]}
        edits = []
        for change in reply["changes"]:
            a, b = change["start"], change["end"]
            fact = sites[a,b]
            assert change["after"] == dest and source[a:b] == source[start:end]
            if (a,b) == (start,end):
                assert fact[0] == "declaration"
                role = kind
            else:
                assert fact[0] == "reference" and fact[2] == [start,end]
                role = fact[3]
            edits.append([a,b,role])
        if stem == "alert" and (line,col) == (28,37):
            (area / "primary.json").write_text(json.dumps(reply, ensure_ascii=False))
        print(json.dumps(dict(profile=stem, at=[line,col], edits=edits, obligations=reply["obligations"],
                              input=reply["runs"][2]["input"], diff=sha256(reply["diff"].encode()).hexdigest(),
                              streams=[run["stream"] for run in reply["runs"]])))
    assert source == (root / unit).read_bytes()
