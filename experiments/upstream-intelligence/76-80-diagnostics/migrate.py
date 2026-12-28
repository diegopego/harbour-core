"""Controlled edits and fresh installed processes."""
from datetime import date
import json
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter

from migration import compare, pin

lab = Path(__file__).resolve().parent
root = lab.parents[2]
authority = sys.argv[4:] == ["--authority"]
area, cli, client = map(Path, sys.argv[1:4])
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
# Two identical physical lines produce a many-to-one ambiguity after deletion.
file.write_text('FUNCTION PartA( n )\n' + '   OutStd( Str( n ) )\n'*2 + '   RETURN n\n')
ask("update")
twins = ask(*query)
assert len(twins["rows"]) == 2 and all(not r["occurrence"] for r in twins["rows"])
file.write_text('FUNCTION PartA( n )\n   OutStd( Str( n ) )\n   RETURN n\n')
ask("update")
single = ask(*query)
merged = compare(single, dict(audit=twins, digest=pin(twins)))
assert merged["changes"][0]["status"] == "review" and len(merged["changes"][0]["previous"]) == 2
report["after_removal"] = merged
edit("AB")
init(profile="alternate")
alt = ask(*query, profile="alternate")
assert set(ids(alt).values()).isdisjoint(ids(base).values())
report["shift"] = shift["rows"]
report["alternate"] = ids(alt)

reference = dict(audit=base, digest=pin(base))
exception = dict(origin="synthetic-test", reason="controlled migration of PartA", until="2027-01-01",
                 occurrence=ids(base)["PARTA"], baseline=pin(base))
def delta(page, ref=reference, until="2027-01-01"):
    return compare(page, ref, [dict(exception, until=until)], date(2026,12,28))

assert delta(shift)["exceptions"][0]["decision"] == "applied"
assert delta(shift, until="2025-01-01")["exceptions"][0]["decision"] == "expired"
assert "baseline.digest" in delta(shift, dict(reference, digest="bad"))["invalid"]
assert "baseline.profile" in delta(alt)["invalid"] and delta(alt)["exceptions"][0]["decision"] == "unmatched"
assert all(r["status"] == "review" for r in delta(duplicate)["changes"])
edit("AC")
assert ask(*query)["state"] == "stale"
ask("update")
replacement = ask(*query)
change = delta(replacement)
assert [x["status"] for x in change["changes"]] == ["excepted","new"]
if authority:
    assert "authority.stack" in replacement["gaps"]
    assert not change["removed"] and len(change["unconfirmed"]) == 1
else:
    assert len(change["removed"]) == 1
header.write_text("#define COST 2\n")
assert ask(*query)["state"] == "stale"
update = ask("update")
changed = ask(*query)
assert "baseline.dependencies" in delta(changed)["invalid"]
assert delta(changed)["exceptions"][0]["decision"] == "unmatched"
clean = area / "fresh"
init(store=clean)
assert ids(ask(*query, store=clean)) == ids(changed)
report["migration"] = dict(replacement=change, header=delta(changed), shift=delta(shift),
    expired=delta(shift, until="2025-01-01"), profile=delta(alt), clean=ids(changed))
file.write_text("FUNCTION Broken(\n")
broken = ask("update", "--details")
assert broken["summary"]["refused"] == 1
assert "current.unavailable" in delta(ask(*query))["invalid"]
history = ask("uses", "--snapshot", str(update["snapshot"]), "--name", "Str")
assert history["state"] == "historical" and len(history["rows"]) == 2
report["failure"] = dict(diagnostic=broken["units"][0]["diagnostic"], historical=history["snapshot"])
report["child_kib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
report["disk_bytes"] = sum(f.stat().st_size for f in state.rglob("*") if f.is_file())
print(json.dumps(report, ensure_ascii=False, indent=2).replace(str(area), "$AREA").replace(str(root), "$CORE"))
