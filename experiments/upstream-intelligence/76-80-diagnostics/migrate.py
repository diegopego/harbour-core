"""Controlled edits and fresh installed processes."""
import json
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter

lab = Path(__file__).resolve().parent
root = lab.parents[2]
area, cli, client = map(Path, sys.argv[1:])
state = area / "state"
src = area / "mixed"
src.mkdir()
unit = "module.prg"
file = src / unit
header = src / "nested.ch"
header.write_text("#define COST 1\n")
(src / "bridge.ch").write_text('#include "nested.ch"\n')
query = ["audit", "--unit", unit, "--name", "Str"]
report = {}


def ask(*args, folder=src, profile="main", store=state):
    start = perf_counter()
    data = subprocess.check_output([cli, "--project", folder, "--profile", profile,
                                    "--state-dir", store, *args])
    ask.ms = round(1000*(perf_counter()-start), 3)
    ask.size = len(data)
    return json.loads(data)


def edit(owners, pad="", duplicate=False):
    body = '#include "bridge.ch"\n' + pad
    for owner in owners:
        body += f"FUNCTION Part{owner}( n )\n"
        body += "   RETURN Str( n )" + (" + Str( n )" if duplicate else "") + "\n"
    file.write_text(body)


def init(**opts):
    ask("init", "--mode", "0", "--file", unit, **opts)
    return ask("index", "--details", **opts)


def ids(page):
    return {r["anchor"]["caller"]:r["occurrence"] for r in page["rows"]}


def sample():
    reply = ask(*query)
    return [ask.ms, reply["composition_ms"], ask.size]


edit("AB")
cold = init()
warm = ask("update")
base = ask(*query)
assert len(ids(base)) == 2 and None not in ids(base).values(), base
report["baseline"] = base
start = perf_counter()
edit("AB", "\n\n")
update = ask("update", "--details")
shift = ask(*query)
report["cost"] = dict(edit_response_ms=round(1000*(perf_counter()-start), 3),
    cold_ms=cold["update_ms"], warm_ms=warm["update_ms"], update_ms=update["update_ms"],
    unit={k:v for k,v in update["units"][0].items() if k.endswith("_ms") or k=="stream_bytes"},
    repeats=[sample() for _ in range(6)])
report["cost"]["startup"] = []
for _ in range(6):
    ask("version")
    report["cost"]["startup"].append(ask.ms)
assert ids(shift) == ids(base) and shift["execution"] != base["execution"]
assert shift["generation"] != base["generation"] and shift["rows"][0]["site"] != base["rows"][0]["site"]
for owners in ("BA","B"):
    edit(owners)
    ask("update")
    page = ask(*query)
    assert ids(page) == {f"PART{x}":ids(base)[f"PART{x}"] for x in owners}
    report[owners] = ids(page)
edit("A", duplicate=True)
ask("update")
duplicate = ask(*query)
assert len(duplicate["rows"]) == 2 and all(not r["occurrence"] and len(r["alternatives"]) == 2
                                           for r in duplicate["rows"]), duplicate
report["duplicates"] = duplicate["rows"]
edit("AB")
init(profile="alternate")
alt = ask(*query, profile="alternate")
assert set(ids(alt).values()).isdisjoint(ids(base).values())
report["shift"] = shift["rows"]
report["alternate"] = ids(alt)
report["child_kib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
report["disk_bytes"] = sum(f.stat().st_size for f in state.rglob("*") if f.is_file())
print(json.dumps(report, ensure_ascii=False, indent=2).replace(str(area), "$AREA").replace(str(root), "$CORE"))
