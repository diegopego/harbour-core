"""Assertions against installed CLI and compiled Harbour process client."""
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from time import perf_counter

area, cli, client, core = map(Path, sys.argv[1:])
fixtures = Path(__file__).with_name("fixtures")
root = area / "project with spaces"
shutil.copytree(fixtures, root)
state = area / "external state"


def invoke(*args, profile="app", project=root, state_dir=state):
    started = perf_counter()
    command = [cli, "--state-dir", state_dir, "--project", project, "--profile", profile, *map(str, args)]
    result = subprocess.run(command, capture_output=True, timeout=180)
    assert result.returncode == 0, (command, result.stderr.decode())
    return json.loads(result.stdout), round((perf_counter() - started) * 1000, 3), len(result.stdout)


def hb(*args, profile="app", executable=cli, project=root):
    return subprocess.run([client, executable, project, state, profile, *args],
                          capture_output=True, timeout=180)


def graph(direction, selector, *args, **kwargs):
    flag = "--id" if ":" in selector else "--name"
    page, _, _ = invoke("call-graph", "--direction", direction, flag, selector, *args, **kwargs)
    assert (page["schema"], page["version"]) == ("hbci.call-graph", 1)
    return page


def init(profile, *files, mode=0):
    invoke("init", "--mode", mode, *(option for file in files for option in ("--file", file)), profile=profile)
    return invoke("index", profile=profile)


first, cold, _ = init("app", "main.prg", "other.prg")
assert first["summary"]["accepted"] == 2, first
assert invoke("update")[0]["snapshot"] == first["snapshot"]
warm = invoke("update")[1]
catalog = invoke("functions", "--name", "LocalLeaf")[0]["rows"]
assert len(catalog) == 2 and all(node["visibility"] == "static" for node in catalog), catalog
local, other = catalog
assert local["module"] != other["module"]
assert graph("callers", "LocalLeaf")["state"] == "ambiguous_symbol"
walk = graph("callees", "Walk", "--depth", 5, "--details")
rows = walk["rows"]
repeated = [edge for edge in rows if edge["destination"] == local["id"] and not edge["nested_scope"]
            and edge["kind"] == "call"]
sites = [site for edge in repeated for site in edge["occurrences"]]
physical_line = [site for site in sites if site["site"]]
assert len(physical_line) == 2 and physical_line[0]["site"][1] == physical_line[1]["site"][1], sites
assert len({row["id"] for row in sites}) == 3, sites
assert any(site.get("preprocessing", {}).get("origin") for site in sites), sites
assert [edge["name"] for edge in rows if edge["state"] == "reference_only"] == ["UNUSED", "LOCALLEAF"], rows
assert any(edge["nested_scope"] for edge in rows)
assert walk["block_creations_observed"] == 2, walk["block_creations"]
sink = next(edge for edge in rows if edge["name"] == "SINK")
arguments = sink["occurrences"][0]["emissions"][0]["arguments"]
assert [(fact["ordinal"], fact["role"]) for fact in arguments] == [(1, "function_ref"), (2, "codeblock")]
assert any(edge["name"] == "EVAL" for edge in rows)
first_common = next(edge for edge in rows if edge["name"] == "COMMON")
assert first_common["depth"] == 2
by_id = {edge["id"]: edge for edge in rows}
assert all(by_id[a]["destination"] == by_id[b]["caller"]
           for edge in rows for a, b in zip(edge["path"], edge["path"][1:]))
assert any(edge["caller"] == edge["destination"] for edge in rows)
nodes = walk["nodes"]
pairs = {(nodes[edge["caller"]]["name"], nodes[edge["destination"]]["name"])
         for edge in rows if edge["kind"] == "call" and edge["destination"]}
assert {("LEFTBRANCH", "RIGHTBRANCH"), ("RIGHTBRANCH", "LEFTBRANCH"),
        ("LEFTBRANCH", "COMMON"), ("RIGHTBRANCH", "COMMON"), ("COMMON", "COMMON")} <= pairs
assert all(node["name"] != "DISCONNECTED" for node in nodes.values())
assert graph("callees", "Disconnected")["rows"] == []
assert {edge["caller"] for edge in graph("callers", other["id"])["rows"]} == {
    graph("callees", "Other")["root"]["id"]}
assert graph("callees", "Walk", "--edge-budget", 1)["truncated"] == "edge_budget"
assert graph("callees", "Walk")["truncated"] == "depth"

harbour = hb("callees", "Walk", "5")
assert harbour.returncode == 0, harbour.stderr
assert json.loads(harbour.stdout)["rows"] == rows
harbour = hb("callers", "Common", "5")
assert harbour.returncode == 0, harbour.stderr
assert json.loads(harbour.stdout)["rows"] == graph("callers", "Common", "--depth", 5, "--details")["rows"]
unknown = hb("callees", '--name="; $x \\ end')
assert unknown.returncode == 3 and b"unknown_symbol" in unknown.stderr, unknown
failed = hb("callees", "Walk", executable=area / "absent CLI")
assert failed.returncode == 6 and b"hbci exit" in failed.stderr, failed
incompatible = area / 'fake "CLI"'
incompatible.write_text("""#!/bin/sh
echo '{"schema":"hbci.call-graph","version":2,"state":"current"}'
""")
incompatible.chmod(0o700)
assert hb("callees", "Walk", executable=incompatible).returncode == 5
transport = area / 'CLI quote "probe"'
unusual = r'name" with \ and ; $HOME'
unusual_project = area / 'root "quote" and ; $x'
expected = [f"--project={unusual_project}", f"--state-dir={state}", "--profile=app",
            "call-graph", "--direction=callees", f"--name={unusual}", "--depth=1", "--details",
            "--limit=1", "--offset=0"]
transport.write_text("#!/usr/bin/python3\nimport sys\n" +
                     f"assert sys.argv[1:] == {expected!r}\n" +
                     f"print({json.dumps(dict(schema='hbci.call-graph', version=1, state='unknown_symbol'))!r})\n")
transport.chmod(0o700)
assert hb("callees", unusual, executable=transport, project=unusual_project).returncode == 3

callback, _, _ = init("callback", "callback.prg")
assert callback["summary"]["accepted"] == 1
apply = graph("callees", "Apply", "--details", profile="callback")
dispatch = next(edge for edge in apply["rows"] if edge["name"] == "EXEC")
assert dispatch["state"] == "unresolved_dynamic" and dispatch["destination"] is None
unused = graph("callers", "NeverCalled", profile="callback")
assert len(unused["rows"]) == 1 and unused["rows"][0]["state"] == "reference_only"

samples = []
for _ in range(12):
    result, elapsed, size = invoke("call-graph", "--direction", "callees", "--name", "Walk", "--depth", 5)
    samples.append(dict(process_ms=elapsed, bytes=size, graph_ms=result["graph_ms"],
                        traversal_ms=result["traversal_ms"], query_peak_rss_kib=result["process_peak_rss_kib"]))
init("other-only", "other.prg", mode=3)
other_view = graph("callees", "Other", profile="other-only")
assert graph("callers", local["id"], profile="other-only")["state"] == "profile_mismatch"
main = root / "main.prg"
main.write_text(main.read_text().replace("STATIC FUNCTION Common()\n   RETURN Common()\n\n", ""))
(root / "moved.prg").write_text("FUNCTION Common()\n   RETURN Common()\n")
assert hb("callees", "Walk").returncode == 4
assert graph("callees", "Other", profile="other-only")["root"] == other_view["root"]
old = graph("callees", "Walk", "--depth", 5, "--details", "--snapshot", walk["snapshot"])
assert old["state"] == "historical" and old["rows"] == rows
invoke("init", "--replace", "--mode", 0, "--file", "main.prg", "--file", "other.prg", "--file", "moved.prg")
changed, invalidation_ms, _ = invoke("update", "--details")
moved = graph("impact", "Common", "--depth", 5)
assert {edge["state"] for edge in moved["rows"]} == {"direct", "candidate"}, moved
harbour = hb("impact", "Common", "5")
assert harbour.returncode == 0, harbour.stderr
assert json.loads(harbour.stdout)["rows"] == graph("impact", "Common", "--depth", 5, "--details")["rows"]
assert changed["summary"]["collected"] == 2 and changed["summary"]["reused"] == 1
assert graph("callers", local["id"])["state"] == "generation_missing"
pin = subprocess.run([cli, "--state-dir", state, "--project", root, "--profile", "app",
                      "call-graph", "--direction", "callees", "--name", "Walk",
                      "--expect-snapshot", str(walk["snapshot"])], capture_output=True, timeout=30)
assert pin.returncode != 0 and "snapshot mudou" in pin.stderr.decode(), pin

provider_counts = {}
for profile, providers, expected in [("missing", (), "external_unresolved"),
                                     ("single", ("first.prg",), "external_candidate"),
                                     ("ambiguous", ("first.prg", "second.prg"), "external_ambiguous")]:
    indexed, _, _ = init(profile, "external.prg", *providers)
    assert indexed["summary"]["accepted"] == 1 + len(providers)
    edges = [edge for edge in graph("callees", "Main", profile=profile)["rows"] if edge["name"] == "CHOOSE"]
    assert len(edges) == 1 and edges[0]["state"] == expected, edges
    assert len(edges[0]["candidates"]) == len(providers)
    provider_counts[profile] = dict(state=expected, candidates=edges[0]["candidates"])

native = """#include "hbapi.h"
HB_FUNC( CHOOSE ) { hb_retni( %s ); }
"""
for index, name in enumerate(("first.c", "second.c"), 1):
    (root / name).write_text(native % index)
link_options = ("observe-link", "--unit", "external.prg", "--lib-dir", core / "lib/linux/gcc",
                "-I", core / "include")
missing = invoke(*link_options, profile="missing")[0]
assert missing["link_status"] != 0
single = invoke(*link_options, "--harbour", "first.prg", profile="single")[0]
assert single["link_status"] == 0, single
selected = graph("callees", "Main", "--build", single["build"], profile="single")["rows"][0]
assert selected["state"] == "build_selected" and selected["destination"] in selected["candidates"], selected
archives = invoke(*link_options, "--archive", "first.c", "--archive", "second.c", "--reverse",
                  profile="ambiguous")[0]
assert archives["link_status"] == 0, archives
archive_selections = []
for context, source in ((archives["build"], "first.c"), (archives["alternate"], "second.c")):
    edge = graph("callees", "Main", "--build", context, "--details", profile="ambiguous")["rows"][0]
    assert edge["state"] == "build_selected" and edge["destination"] is None, edge
    claim = edge["occurrences"][0]["link"]["selection"]
    assert claim["provider_source"] == source, edge
    archive_selections.append(dict(build=context, source=source, object_sha256=claim["object_sha256"]))

embedded, _, _ = init("embedded", "embedded.prg", "embedded_other.prg")
assert embedded["summary"]["accepted"] == 2
edge, = graph("callees", "Probe", "--details", profile="embedded")["rows"]
assert edge["state"] == "local_native_entry" and not edge["candidates"], edge
assert edge["occurrences"][0]["compiler"]["local"] and edge["occurrences"][0]["preprocessing"]["origin"]
assert graph("callers", "Embedded", profile="embedded")["rows"] == []

real = dict(profile="rtl", project=core, state_dir=area / "core-state")
invoke("init", "--make", "rtl", "--file", "src/rtl/alert.prg", "--file", "src/rtl/errsys.prg", **real)
core_index = invoke("index", **real)[0]
assert core_index["summary"]["accepted"] == 2, core_index
alert = graph("callees", "Alert", **real)
assert any(edge["name"] == "HB_GTALERT" for edge in alert["rows"]), alert
core_callers = graph("impact", "Alert", "--details", **real)
assert any(edge["state"] == "candidate" and any(
    site["site"][0].endswith("/errsys.prg") for site in edge["occurrences"] if site["site"])
           for edge in core_callers["rows"]), core_callers

print(json.dumps(dict(cold_ms=cold, warm_ms=warm, query_samples=samples,
                      children_peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                      storage_bytes=sum(p.stat().st_size for p in state.rglob("*") if p.is_file()),
                      invalidation_ms=invalidation_ms, update_summary=changed["summary"],
                      walk_relationships=len(rows), moved_impact=len(moved["rows"]),
                      core_relationships=alert["observed"], core_impact=core_callers["observed"],
                      evidence=dict(
                          snapshots=dict(before=walk["snapshot"], after=moved["snapshot"]),
                          statics=[local["id"], other["id"]],
                          calls=[dict(id=site["id"], position=site["site"][1:3] if site["site"] else None,
                                      pp_origin=site.get("preprocessing", {}).get("origin")) for site in sites],
                          common_path=[dict(id=identity, caller=by_id[identity]["caller"],
                                            destination=by_id[identity]["destination"])
                                       for identity in first_common["path"]],
                          argument_roles=[dict(ordinal=fact["ordinal"], role=fact["role"]) for fact in arguments],
                          providers=provider_counts, archive_selections=archive_selections,
                          harbour_selection=dict(build=single["build"], destination=selected["destination"]),
                          native_local=dict(state=edge["state"], candidates=edge["candidates"]),
                          client_matches=["callees", "callers", "impact"])), indent=2))
