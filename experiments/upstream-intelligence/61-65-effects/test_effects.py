"""Test public surfaces in separate processes, including historical and clean views."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter

lab = Path(__file__).resolve().parent
core = lab.parents[2]
area, cli, client, baseline = map(Path, sys.argv[1:])
project = area / "project"
shutil.copytree(lab / "fixtures", project)
shutil.copyfile(lab.parent / "60a-60e-architecture/fixtures/graph.prg", project / "graph.prg")
shutil.copyfile(core / "tests/passref.prg", project / "passref.prg")
state = area / "state"


def invoke(*args, tool=cli, store=state, profile="fx"):
    cmd = [tool, "--project", project, "--state-dir", store, "--profile", profile, *map(str, args)]
    start = perf_counter()
    result = subprocess.run(cmd, capture_output=True, timeout=60)
    ms = (perf_counter() - start) * 1000
    assert not result.returncode, (cmd, result.stderr)
    return json.loads(result.stdout), round(ms, 3), len(result.stdout)


def init(files, **options):
    invoke("init", "--mode", 0, "-I", core / "include",
           *(part for f in files for part in ("--file", f)), **options)
    data, ms, _ = invoke("index", "--details", **options)
    assert data["summary"]["accepted"] == len(files), data
    return dict(total_ms=ms, **{k: round(sum(u.get(k, 0) for u in data["units"]), 3)
                              for k in ("collect_ms", "decode_ms", "persist_ms")})


def query(name, *args, **options):
    data, _, _ = invoke("effects", "--name", name, "--limit", 100, *args, **options)
    assert data["schema"] == "hbci.effects" and data["version"] == 1
    while data["next_offset"] is not None:
        page, _, _ = invoke("effects", "--name", name, "--limit", 100, "--offset", data["next_offset"],
                            "--expect-snapshot", data["snapshot"], *args, **options)
        data["rows"].extend(page["rows"])
        data["next_offset"] = page["next_offset"]
    assert data["observed"] == len(data["rows"])
    return data


def rows(name, effect, *args, **options):
    return query(name, "--effect", effect, *args, **options)["rows"]


files = sorted(p.name for p in project.glob("*.prg") if p.name != "passref.prg")
cold = init(files)
first = query("Main")
assert not first["summaries_reused"] and first["state"] == "current"
warm = query("Main")
assert warm["summaries_reused"] == 3 and warm["rows"] == first["rows"] == query("Main", "--fresh")["rows"]
for cache in state.rglob("effects-v1/*.json"):
    cache.write_text("truncated")
repaired = query("Main")
assert not repaired["summaries_reused"] and repaired["rows"] == first["rows"]
writes = rows("Main", "write", "--variable", "X")
assert len(writes) == 5 and len({tuple(r["targets"]) for r in writes}) == 1
assert all(r["first_missing"] == "link_selection" for r in writes if r["path"])
assert [r["certainty"] for r in rows("Change", "write")] == ["mandatory", "possible"]
assert rows("Change", "write")[1]["branches"]
assert len(rows("Main", "read", "--variable", "X")) >= 4
assert any(r["first_missing"] == "external_provider" for r in rows("FlowUnknown", "unknown"))
for name in ("FlowChain", "FlowMutual", "Again"):
    assert query(name, "--call-depth", 8)["truncated"] == "context_budget"
assert len([n for n in invoke("value-flow", "--name", "Early")[0]["rows"] if n["kind"] == "return"]) == 2
assert rows("Early", "write")[0]["certainty"] == "possible"
aliases = {r["name"]: r["origins"] for r in rows("Shared", "alias")}
assert aliases["A"] == aliases["ALIASA"] != aliases["B"]
assert aliases["H"] == aliases["OTHER"] and aliases["O"] == aliases["ALIASO"]
assert "external_provider" in aliases["COPYA"][0]
assert any(r.get("origins") == aliases["A"] for r in rows("Shared", "write") if r["function"] == "TOUCH")
assert any(r["mode"] == "reachable_content" for r in rows("Shared", "write", "--variable", "A"))
assert {r["mode"] for r in rows("Shared", "argument") if r["function"] == "TOUCH"} == {
    "assignment", "reachable_content"}
unknown = next(r for r in rows("UnknownAlias", "write") if r["mode"] == "reachable_content")
assert len(unknown["origins"]) == 2 and unknown["storage"] == "unknown"
assert {r["name"] for r in rows("Counter", "capture")} == {"N"}
blocks = {r["name"]: r["origins"] for r in rows("Blocks", "alias")}
assert blocks["FIRST"] == blocks["ALIASB"] != blocks["SECOND"]
for effect in ("create", "capture", "pass", "store", "escape", "invoke"):
    assert rows("Blocks", effect), effect
assert rows("Counter", "escape")[0]["origins"] == [rows("Counter", "create")[0]["site"]]
external = rows("Scopes", "external")
labels = {r["binding"]["scope_label"] for r in external if "binding" in r}
assert {"PUBLIC", "MEMVAR", "PRIVATE", "THREAD STATIC"} <= labels
assert any(r.get("operation") == "static_write" for r in rows("Tick", "external"))
assert any(r["binding"]["scope_label"] == "undeclared" for r in rows("Ambiguous", "external"))
assert any(r["binding"]["scope_label"] == "FIELD" for r in rows("FieldValue9", "external"))
examples = []
for name, effect in (("Main", "write"), ("Change", "argument"), ("Shared", "alias"),
                     ("Counter", "escape"), ("Scopes", "external"), ("FlowUnknown", "unknown")):
    data = json.loads(subprocess.check_output([client, cli, project, state, "fx", "effects", name,
                                              "4", effect, "", "2"], timeout=30))
    assert data["rows"] == rows(name, effect) and data["snapshot"] == first["snapshot"]
    examples.append([name, effect, len(data["rows"])])

# The same question and projection on an actual Core test, without executing it.
real = ["passref.prg"]
for tool, store in ((baseline, area / "base"), (cli, state)):
    init(real, tool=tool, store=store, profile="real")
    value = invoke("value-flow", "--name", "Main", "--limit", 100,
                   tool=tool, store=store, profile="real")[0]
    projection = [(r["kind"], r.get("name"), r.get("offset")) for r in value["rows"]]
    if tool == baseline:
        old = projection
    else:
        assert old == projection
assert {r["name"] for r in rows("Main", "alias", profile="real") if r.get("mode") == "reference"} == {"A", "B"}

samples = []
for i in range(8):
    startup = invoke("version")[1]
    for fresh in ((True, False) if i % 2 else (False, True)):
        data, elapsed, size = invoke("effects", "--name", "Main", "--effect", "write", "--limit", 100,
                                     *(["--fresh"] if fresh else []))
        assert data["rows"] == [r for r in first["rows"] if r["effect"] == "write"]
        start = perf_counter()
        payload = json.dumps(data["rows"], ensure_ascii=False, separators=(",", ":")).encode()
        samples.append(dict(fresh=fresh, version_ms=startup, process_ms=elapsed, bytes=size,
                            rows_bytes=len(payload), encode_rows_ms=round((perf_counter() - start) * 1000, 3),
                            **{key: data[key] for key in ("construction_ms", "composition_ms",
                               "traversal_ms", "process_peak_rss_kib", "summaries_reused")}))

leaf = project / "leaf.prg"
stamp = leaf.stat().st_mtime_ns
start = perf_counter()
leaf.write_text("PROCEDURE Change( a, b, flag )\n   RETURN\n")
os.utime(leaf, ns=(stamp, stamp))
assert query("Main")["state"] == "stale"
update, update_ms, _ = invoke("update", "--details")
changed = query("Main")
latency = round((perf_counter() - start) * 1000, 3)
assert changed["summaries_reused"] == 2 and update["summary"]["collected"] == 1
assert not rows("Main", "argument")
assert query("Main", "--snapshot", first["snapshot"])["rows"] == first["rows"]
hist = json.loads(subprocess.check_output([client, cli, project, state, "fx", "effects", "Main",
                                           "4", "write", str(first["snapshot"]), "2"]))
assert hist["state"] == "historical" and hist["rows"] == rows("Main", "write", "--snapshot", first["snapshot"])
init(files, store=area / "clean")


def normalized(page):
    return [(r["effect"], r["function"], r["name"], r["offset"], r["certainty"],
             r.get("first_missing"), [(p["name"], p["resolution"]) for p in r["path"]])
            for r in page["rows"]]


assert normalized(changed) == normalized(query("Main", store=area / "clean"))
init(["main.prg", "middle.prg"], profile="absent")
assert any(r.get("local_gap") == "external_provider" for r in rows("Main", "unknown", profile="absent"))
print(json.dumps(dict(cold=cold, examples=examples, runtime_baseline_projection=len(old),
                      startup_proxy="version", samples=samples, edit_to_answer_ms=latency, update_ms=update_ms,
                      reused_after_edit=changed["summaries_reused"], clean_equal=True,
                      state_bytes=sum(f.stat().st_size for f in state.rglob("*") if f.is_file()),
                      cache_bytes=sum(f.stat().st_size for f in state.rglob("effects-v1/*.json"))), indent=2))
