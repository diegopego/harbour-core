"""Only this coordinator inspects binaries. Installed queries consume a pinned projection."""
import json
from pathlib import Path
import sys
from uuid import uuid4

lab = Path(__file__).resolve().parent
sys.path.insert(0, str(lab.parent / "60a-60e-architecture"))
from project import digest, fixture, run_build, manifest, witness
from public import Project
from ledger import save, envelope

area, cli, client, hbmk = map(Path, sys.argv[1:])
app = area / "app"
fixture(app)
out = []
for variant in ("leaf", "alternate"):
    if variant == "alternate":
        (app / "leaf.prg").rename(app / "alternate.prg")
        (app / "alternate.prg").write_text("FUNCTION MyFunc1( p )\n   RETURN p + 4\n")
        hbm = app / "app.hbm"
        hbm.write_text(hbm.read_text().replace("leaf.prg", "alternate.prg"))
    work = area / variant
    proc, session = run_build(app, hbmk, work)
    assert not proc.returncode, session["trace"][-1000:]
    receipt = manifest(app, work, session)
    edges = witness(work, receipt)
    assert edges[-1]["provider"] == variant + ".o"
    assert all(digest(app / name) == sha for name, sha in receipt["inputs"].items())
    p = Project(area, app, variant, cli, client, [name + ".prg" for name in receipt["units"]])
    assert p.ask("index")["summary"]["accepted"] == 4
    assert p.ask("uses", "--name", "MyFunc")["rows"][0]["state"] == "external_candidate"
    events = [dict(edge, product=receipt["product"], recipe_profile=receipt["profile"],
                   provider_sha=receipt["units"][Path(edge["provider"]).stem][".o"]) for edge in edges]
    trace = dict(session=uuid4().hex, artifact=receipt["product"], events=events, thread="ST",
                 inputs={name: sha for name, sha in receipt["inputs"].items() if name.endswith((".prg", ".ch"))})
    pin = p.attach(area / (variant + ".json"), "Main", trace, "elf")
    result = p.compare("Main", pin)
    assert [r["evidence"] for r in result["rows"]] == events
    assert not p.query("Main")["rows"]
    if out:
        assert "snapshot" in p.query("Main", previous, fail=True)
    previous = pin
    events[0]["product"] = "0" * 64
    mixed = save(area / "bad.json", envelope(trace, result["entry"]["binding"], "elf"))
    assert "ELF" in p.query("Main", mixed, fail=True)
    out.append(result["rows"])
print(json.dumps(out, indent=2))
