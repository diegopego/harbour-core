"""Cross-check direct by-reference paths, dropped expressions and PP lineage."""
from pathlib import Path
import json
import subprocess
import sys

area = Path(sys.argv[1])
root = area / "paths"
root.mkdir()
prefix = area / "current"
release = (prefix / "lib/hbci/current").resolve()
sys.path.insert(0, str(release))
from live import recipe, invoke

source = root / "paths.prg"
run = "1" * 32
for label, directive, statement in (
    ("do", "", "DO Receiver WITH payload"),
    ("argument", "", "Receiver( @payload )"),
    ("duplicate", "#xtranslate Twice( <e> ) => { <e>, <e> }", "RETURN Twice( payload )"),
    ("join", "#xtranslate Glue( <a>, <b> ) => <a><b>", "RETURN Glue( pay, load )"),
    ("discard", "", "RETURN IIf( .F., payload, 42 )"),
):
    source.write_text(f"{directive}\nFUNCTION SendValue( payload )\n   {statement}\n")
    config = recipe(area, source, [], [], 3, installation=release, cwd=root)
    config["environment"] = dict(config["environment"], HBCI_PREVIEW="1")
    events = area / (label + ".tsv")
    status, _, _, _ = invoke(config, config["compiler"]["path"], area / label, run, events)
    assert not status.returncode, status.stderr
    rows = [line.split("\t") for line in events.read_text().splitlines()]
    facts = [r for r in rows if r[0] in ("bind", "pp-expand", "pp-step", "eliminated", "discard-iif")]
    cmd = [prefix / "bin/hbci", "--project", root, "--state-dir", area / "paths-state", "--profile", label]

    def cli(*args):
        p = subprocess.run([*cmd, *args], cwd=root, capture_output=True, timeout=60)
        assert p.returncode in (0, 3), p.stderr
        return json.loads(p.stdout)

    cli("init", "--file", source.name)
    assert cli("index")["summary"]["accepted"] == 1
    reply = cli("rename-preview", "--at", source.name, "2", "21", "--to", "ProposedArgument")
    if label in ("do", "argument"):
        assert any(r[0] == "bind" and r[4] == "A" for r in facts)
    else:
        assert reply["decision"] == "refused" and "diff" not in reply
        if label == "discard":
            assert "IIf" in reply["reason"] and any(r[0] == "eliminated" for r in facts)
        else:
            assert "PP" in reply["reason"]
            if label == "join":
                assert any(r[0] == "pp-step" and r[2] == "join" for r in facts)
            else:
                assert len([r for r in facts if r[0] == "bind"]) == 2
    print(json.dumps(dict(case=label, facts=facts, decision=reply["decision"], reason=reply.get("reason"))))
