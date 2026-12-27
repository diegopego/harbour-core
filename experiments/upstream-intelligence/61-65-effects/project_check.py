"""Closed hbmk2 project. Revalidate both ELF edges before composing any leaf effect."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

lab = Path(__file__).resolve().parent
sys.path.insert(0, str(lab.parent / "60a-60e-architecture"))
from project import ROOT, digest, fixture, identity, manifest, run_build, witness
from facts import read_facts
from isolated import observe

area, hbmk, cli = map(Path, sys.argv[1:])
area.mkdir()
app = area / "source"
fixture(app)
leaf = app / "leaf.prg"
header = app / "profile.ch"
nested = app / "flags.ch"
header.rename(nested)
header.write_text('#include "flags.ch"\n')
hbm = app / "app.hbm"
original = hbm.read_text()
unchanged = [digest(app / p) for p in ("main.prg", "middle.prg")]
runs = {}
work = None
last_recipe = None


def summary(directory, receipt):
    edges = witness(directory, receipt)
    assert len(edges) == 2 and all(e["build"] == receipt["build"] for e in edges)
    assert edges[0]["provider"] == edges[1]["object"]
    provider = Path(edges[1]["provider"]).stem
    unit = read_facts(directory / (provider + ".c.hbci8b"))
    effects = [dict(kind="possible_static_write", offset=pc, slot=slot, line=line)
               for op, pc, slot, line in unit["functions"]["MYFUNC1:0"]["events"] if op == "Z"]
    return dict(provider=provider, effects=effects, path=edges, build=receipt["build"],
                product=receipt["product"], coverage="direct_POPSTATIC_only")



def compare_public(receipt, result):
    """Differential control only. The selected path comes exclusively from the PIE."""
    profile = receipt["profile"] + "-" + result["provider"]
    command = [cli, "--project", app, "--profile", profile, "--state-dir", area / "state"]

    def query(*args):
        return json.loads(subprocess.check_output([*command, *args], timeout=30))

    if profile not in initialized:
        query("init", "--mode", "0", "-DHBMK_HAS_APP=1", "-I", ROOT / "include", "-I", app,
              *(["-DALTERNATE"] if receipt["profile"] == "alternate" else []),
              *(arg for u in receipt["units"] for arg in ("--file", u + ".prg")))
        initialized.add(profile)
    indexed = query("update")
    assert indexed["summary"]["accepted"] == len(receipt["units"])
    answer = query("effects", "--name", "Main", "--limit", "100")
    assert answer["state"] == "current" and answer["next_offset"] is None
    calls = [(r["function"], r["name"], r["offset"]) for r in answer["rows"]
             if r["effect"] == "call" and r["resolution"] == "possible_provider"]
    assert calls == [(e["function"].split(":")[0], e["target"].split(":")[0], e["offset"])
                     for e in result["path"]], calls
    writes = [r for r in answer["rows"] if r.get("operation") == "static_write"]
    assert all(r["first_missing"] == "link_selection" for r in writes)
    assert [(r["offset"], r["static_slot"]) for r in writes] == [
        (e["offset"], e["slot"]) for e in result["effects"]]
    assert all(digest(app / name) == sha for name, sha in receipt["inputs"].items())
    return dict(profile=profile, snapshot=answer["snapshot"], conditional_calls=calls,
                conditional_writes=len(writes), reused=answer["summaries_reused"])


initialized = set()

def rebuild(label, alternate=False, fail=False):
    global work, last_recipe
    # Closed inventory. Any CH or build descriptor may affect every unit.
    recipe = identity([alternate, digest(hbmk), [(p.name, digest(p)) for p in sorted(app.iterdir())
                       if p.suffix in (".ch", ".hbp", ".hbm", ".hbc")]])
    if recipe != last_recipe:
        work = area / ("work-" + label)
    answers = []
    for directory in (work, area / ("clean-" + label)):
        proc, session = run_build(app, hbmk, directory, alternate=alternate)
        if fail:
            assert proc.returncode and "HB_FUN_MYFUNC1" in session["trace"], session["trace"][-500:]
            assert not json.loads((directory / "session-status.json").read_text())["complete"]
            continue
        assert not proc.returncode, session["trace"][-1000:]
        receipt = manifest(app, directory, session)
        assert all(digest(app / name) == sha for name, sha in receipt["inputs"].items())
        started = perf_counter()
        result = summary(directory, receipt)
        result.update(verify_compose_ms=round((perf_counter() - started) * 1000, 3),
                      build_ms=round(session["ms"], 3), compiled=session["compiled"],
                      facts={name: digest(directory / (name + ".c.hbci8b")) for name in session["units"]})
        answers.append(result)
    if fail:
        runs[label] = dict(current=False, first_missing="HB_FUN_MYFUNC1", clean_failure=True,
                           historical=json.loads((area / "last.json").read_text())["build"])
        return
    current, clean = answers
    for key in ("provider", "effects", "facts"):
        assert current[key] == clean[key], (label, key, current, clean)
    assert [digest(app / p) for p in ("main.prg", "middle.prg")] == unchanged
    current.update(clean_equal=True, recipe=recipe, clean_ms=clean["build_ms"])
    runs[label] = current
    receipt = json.loads((work / "receipt.json").read_text())
    current["differential"] = compare_public(receipt, current)
    (area / "last.json").write_text(json.dumps(current))
    last_recipe = recipe
    return receipt


def unchecked(directory, receipt):
    # Deliberately omit the external freshness check in this control only.
    env = dict(PATH=os.defpath, LC_ALL="C", TZ="UTC", TMPDIR=str(directory), HBCI8B="1",
               HB_INSTALL_PREFIX=str(ROOT), HB_INSTALL_BIN=str(hbmk.parent),
               HB_INSTALL_INC=str(ROOT / "include"), HB_INSTALL_LIB=str(ROOT / "lib/linux/gcc"))
    p = subprocess.run(receipt["recipe"], cwd=app, env=env, capture_output=True, timeout=60)
    return dict(status=p.returncode, old_product=(directory / "app").exists() and
                digest(directory / "app") == receipt["product"])


initial = rebuild("cold")
runs["cold"]["session"] = observe(work / "app", "22")
rebuild("warm")
assert not runs["warm"]["compiled"]
stamp = int(leaf.stat().st_mtime)
raw = {}
for label, body in (("same_effect", "   RETURN p + 2"),
                    ("changed_effect", "   STATIC seen\n   seen := p\n   RETURN seen + 3")):
    leaf.write_text("FUNCTION MyFunc1( p )\n" + body + "\n")
    os.utime(leaf, (stamp, stamp))
    raw[label] = unchecked(work, initial)
    initial = rebuild(label)
    runs[label]["session"] = observe(work / "app", "23" if label == "same_effect" else "24")
assert runs["cold"]["effects"] == runs["same_effect"]["effects"] == []
assert runs["changed_effect"]["effects"]
nested.write_text(nested.read_text().replace("VALUE 1", "VALUE 7"))
standard = rebuild("transitive")
assert runs["transitive"]["facts"]["independent"] != runs["changed_effect"]["facts"]["independent"]
other = rebuild("profile", True)
assert runs["profile"]["facts"]["independent"] != runs["transitive"]["facts"]["independent"]
try:
    summary(work, standard)
except ValueError as error:
    raw["incompatible"] = str(error)
else:
    raise AssertionError("mixed profiles")
leaf.unlink()
hbm.write_text(original.replace("leaf.prg\n", ""))
raw["removal"] = unchecked(work, other)
rebuild("removed", True, True)
assert runs["removed"]["historical"] == other["build"]
(app / "alternate.prg").write_text("FUNCTION MyFunc1( p )\n   RETURN p + 4\n")
hbm.write_text(original.replace("leaf.prg", "alternate.prg"))
rebuild("replacement", True)
runs["replacement"]["session"] = observe(work / "app", "25")
assert runs["replacement"]["provider"] == "alternate" and not runs["replacement"]["effects"]
print(json.dumps(dict(unchecked=raw, callers=unchanged, runs=runs), indent=2))
