"""Independent assertions against the installed CLI and compiled Harbour client."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter

area, cli, core = map(Path, sys.argv[1:])
root = area / "project"
state = area / "state"
shutil.copytree(Path(__file__).with_name("fixtures"), root)


def invoke(*args, profile="app", state_dir=state):
    command = [cli, "--state-dir", state_dir, "--project", root, "--profile", profile, *map(str, args)]
    started = perf_counter()
    result = subprocess.run(command, capture_output=True, timeout=180)
    elapsed = (perf_counter() - started) * 1000
    assert result.returncode == 0, (command, result.stderr.decode())
    return json.loads(result.stdout), round(elapsed, 3), len(result.stdout)


def init(profile, files, mode=0, state_dir=state):
    invoke("init", "--mode", mode, *(part for file in files for part in ("--file", file)),
           profile=profile, state_dir=state_dir)
    return invoke("index", profile=profile, state_dir=state_dir)


def flow(name, *args, **kwargs):
    result, _, _ = invoke("value-flow", "--name", name, "--limit", 100, "--details", *args, **kwargs)
    assert (result["schema"], result["version"]) == ("hbci.value-flow", 1)
    assert result["next_offset"] is None or "--limit" in args, result
    return result


def pick(page, kind, name=None, operand=None):
    matches = [row for row in page["rows"] if row["kind"] == kind and
               (name is None or row.get("name") == name) and
               (operand is None or row.get("operand") == operand)]
    assert len(matches) == 1, (kind, name, operand, matches)
    return matches[0]


def details(page, name, kind):
    return [row for row in page["rows"] if row.get("name") == name and row["kind"] == kind]


def traverse(entry, node, direction, *args, **kwargs):
    return flow(entry, "--value", node["id"], "--direction", direction, *args, **kwargs)




files = ("main.prg", "middle.prg", "leaf.prg", "controls.prg")
first, cold, _ = init("app", files)
assert first["summary"]["accepted"] == 4, first
warm, warm_ms, _ = invoke("update")
assert warm["summary"]["reused"] == 4 and warm["snapshot"] == first["snapshot"], warm
main = flow("Main")
b = pick(main, "write", "B")
a = pick(main, "write", "A")
consumer = next(row for row in main["rows"] if row["kind"] == "binary" and not row["context"])
forward = traverse("Main", b, "forward")
backward = traverse("Main", consumer, "backward")
path_kinds = ["reaching_definition", "data", "actual_to_formal", "reaching_definition", "data",
              "actual_to_formal", "reaching_definition", "data", "data", "return_to_result",
              "data", "reaching_definition", "data", "return_to_result", "data",
              "reaching_definition", "data"]
primary_path = None
edge_lookup = {edge["id"]: edge for edge in forward["rows"]}
for edge in forward["rows"]:
    if edge["target"]["id"] != consumer["id"]:
        continue
    chain = [edge_lookup[i] for i in edge["path"]]
    if [e["relation"] for e in chain] == path_kinds:
        assert chain[0]["source"]["id"] == b["id"]
        assert all(x["target"]["id"] == y["source"]["id"] for x, y in zip(chain, chain[1:]))
        assert a["id"] in {e["target"]["id"] for e in chain}
        primary_path = chain
assert primary_path is not None, forward
assert sum(e["state"] == "possible_provider" for e in primary_path) == 4
assert any(edge["source"]["id"] == b["id"] for edge in backward["rows"])

linked, _, _ = invoke("observe-link", "--unit", "main.prg", "--harbour", "middle.prg",
                       "--harbour", "leaf.prg", "--lib-dir", core / "lib/linux/gcc", "-I", core / "include")
assert linked["link_status"] == 0, linked
linked_forward = traverse("Main", b, "forward", "--build", linked["build"])
assert any(edge["state"] == "build_selected" for edge in linked_forward["rows"]), linked_forward
second_link, _, _ = invoke("observe-link", "--unit", "middle.prg", "--harbour", "main.prg",
                            "--harbour", "leaf.prg", "--lib-dir", core / "lib/linux/gcc", "-I", core / "include")
assert second_link["link_status"] == 0, second_link
leaf_link = traverse("Main", b, "forward", "--build", second_link["build"])
assert any(edge["state"] == "build_selected" and edge["target"]["unit"].endswith("/leaf.prg")
           for edge in leaf_link["rows"]), leaf_link

independent = flow("Independent")
for name, expected, forbidden in (("A", 10, 20), ("B", 20, 10)):
    origins = traverse("Independent", pick(independent, "write", name), "backward")
    literals = {edge["source"].get("operand") for edge in origins["rows"] if edge["source"]["kind"] == "literal"}
    assert expected in literals and forbidden not in literals, literals
repeated = flow("Repeated")
sites = details(repeated, "DOUBLEVALUE", "call_result")
assert len(sites) == len({row["occurrence"] for row in sites}) == 4, sites
assert any(row.get("origin_nodes") and any(step["kind"] == "define" for step in row["origin_nodes"].values())
           for row in sites), sites
overwrite = flow("Overwrite")
origins = traverse("Overwrite", pick(overwrite, "return"), "backward")
assert [row["source"]["operand"] for row in origins["rows"] if row["source"]["kind"] == "literal"] == [20]
branches = flow("Branches")
assert len([row for row in branches["rows"] if row["kind"] == "return"]) == 2, branches
read = next(row for row in branches["rows"] if row["kind"] == "read" and row.get("name") == "X")
origins = traverse("Branches", read, "backward")
assert {row["source"]["operand"] for row in origins["rows"] if row["source"]["kind"] == "literal"} >= {5, 7}
assert any(row["kind"] == "branch" and len(row["successors"]) == 2 for row in branches["rows"])
assert [row["operand"] for row in flow("Dead")["rows"] if row["kind"] == "literal"] == [5]

binding = flow("Binding")
actuals = [row for row in binding["rows"] if row["kind"] == "actual" and not row["context"]]
assert [row["argument"]["role"] for row in actuals] == ["omitted", "nil", "reference", "function_ref",
                                                       "codeblock", "expression"], actuals
assert actuals[-1]["binding"] == "extra_variadic"
assert pick(binding, "reference", "X")["slot"] == 1
trailing = flow("Trailing")
assert pick(trailing, "unsupplied_actual")["ordinal"] == 2
assert any(row["first_missing"] == "dynamic_dispatch" for row in binding["gaps"]), binding
block_flow = traverse("Binding", actuals[4], "forward")
assert any(edge["relation"] == "dynamic_receiver" for edge in block_flow["rows"]), block_flow
reference_flow = traverse("Binding", actuals[3], "forward")
assert any(edge["target"].get("name") == "TARGET" and edge["target"]["kind"] == "formal"
           for edge in reference_flow["rows"]), reference_flow
assert any(edge["state"] == "unresolved" and edge["target"].get("first_missing") == "dynamic_dispatch"
           for edge in reference_flow["rows"]), reference_flow
recursive = flow("Recursive", "--call-depth", 2)
assert recursive["contexts"] == 3 and any(row["first_missing"] == "context_budget" for row in recursive["gaps"])
self_recursive = flow("SelfRecursive", "--call-depth", 2)
assert self_recursive["contexts"] == 3
assert any(row["first_missing"] == "context_budget" for row in self_recursive["gaps"])

assert init("missing", files[:2])[0]["summary"]["accepted"] == 2
missing = flow("Main", profile="missing")
assert any(row["kind"] == "gap" and row["first_missing"] == "external_provider" and row["context"]
           for row in missing["rows"])
assert init("gc3", files, 3)[0]["summary"]["accepted"] == 4
assert len(details(flow("Main", profile="gc3"), "X", "write")) == 1
assert init("two-callers", files)[0]["summary"]["accepted"] == 4
controls = root / "controls.prg"
controls.write_text(controls.read_text() + "\nFUNCTION OtherCaller()\n   RETURN MyFunc( 8 )\n")
invoke("update", profile="two-callers")
second_caller = flow("OtherCaller", profile="two-callers")
assert details(second_caller, "MYFUNC", "call_result") and len(details(second_caller, "X", "write")) == 1
controls.write_text(controls.read_text().split("\nFUNCTION OtherCaller()")[0].rstrip() + "\n")
invoke("update")
main = flow("Main")
b = pick(main, "write", "B")

page = traverse("Main", b, "forward", "--limit", 1)
assert page["next_offset"] == 1
assert traverse("Main", b, "forward", "--edge-budget", 1)["truncated"] == "edge_budget"
queries = []
for _ in range(12):
    response, elapsed, size = invoke("value-flow", "--name", "Main", "--value", b["id"],
                                     "--direction", "forward", "--limit", 25)
    serialized = perf_counter()
    json.dumps(response, separators=(",", ":"), ensure_ascii=False)
    serialization_ms = round((perf_counter() - serialized) * 1000, 3)
    queries.append(dict(process_ms=elapsed, bytes=size, serialization_replay_ms=serialization_ms, value_construction_ms=response["construction_ms"],
                        build_relationship_ms=response["build_relationship_ms"], traversal_ms=response["traversal_ms"],
                        rss_kib=response["process_peak_rss_kib"], generations_read=response["generations_read"]))
startup = [invoke("version")[1] for _ in range(12)]
client = subprocess.run([area / "client", cli, root, state, "app", "forward", "Main", "32", b["id"], "", "1"],
                        capture_output=True, timeout=180)
assert client.returncode == 0, client.stderr
assert json.loads(client.stdout)["rows"] == traverse("Main", b, "forward")["rows"]

leaf = root / "leaf.prg"
leaf.write_text("FUNCTION MyFunc1( p )\n   IF p > 0\n      RETURN p + 11\n   ENDIF\n   RETURN p * 17\n")
stale = flow("Main")
assert stale["state"] == "stale"
stale_client = subprocess.run([area / "client", cli, root, state, "app", "forward", "Main"],
                              capture_output=True, timeout=20)
assert stale_client.returncode == 4 and b"stale" in stale_client.stderr
updated, update_ms, _ = invoke("update")
assert updated["summary"]["collected"] == 1 and updated["summary"]["reused"] == 3, updated
changed = flow("Main")
historical = flow("Main", "--snapshot", main["snapshot"])
assert historical["state"] == "historical" and historical["rows"] == main["rows"]
historical_client = subprocess.run([area / "client", cli, root, state, "app", "backward", "Main",
                                    "32", "", str(main["snapshot"])], capture_output=True, timeout=20)
assert historical_client.returncode == 0, historical_client.stderr
assert json.loads(historical_client.stdout)["rows"] == historical["rows"]
old_id = next(row["routine"] for row in main["rows"] if row["context"] and row["unit"].endswith("/leaf.prg"))
assert invoke("value-flow", "--id", old_id)[0]["state"] == "profile_mismatch"
assert len([row for row in changed["rows"] if row["kind"] == "return" and row["unit"].endswith("/leaf.prg")]) == 2
clean = area / "clean"
init("app", files, state_dir=clean)
clean_main = flow("Main", state_dir=clean)


def shape(page):
    return [(row["kind"], row.get("opcode"), row.get("operand"), row.get("offset"),
             row.get("name"), Path(row["unit"]).name, len(row["context"])) for row in page["rows"]]


assert shape(changed) == shape(clean_main)


def projected_edges(page):
    def endpoint(node):
        return (Path(node["unit"]).name, node["kind"], node.get("offset"), node.get("ordinal"), len(node["context"]))

    return [(endpoint(edge["source"]), endpoint(edge["target"]), edge["relation"], edge["state"])
            for edge in page["rows"]]


assert projected_edges(traverse("Main", pick(changed, "write", "B"), "forward")) == projected_edges(
    traverse("Main", pick(clean_main, "write", "B"), "forward", state_dir=clean))
middle = root / "middle.prg"
middle.write_text(middle.read_text().replace("LOCAL x :=", "x :="))
invoke("update")
ambiguous = flow("Main")
assert {row["first_missing"] for row in ambiguous["gaps"]} >= {"dynamic_binding_write", "dynamic_binding_read"}
middle.write_text(middle.read_text().replace("   x :=", "   LOCAL x :="))
main_file = root / "main.prg"
(root / "main.ch").write_text("#define THROUGH_CH( v ) MyFunc( v )\n")
main_file.write_text('#include "main.ch"\n' + main_file.read_text().replace("MyFunc( b )", "THROUGH_CH( b )"))
invoke("update")
expanded_main = flow("Main")
expanded = pick(expanded_main, "call_result", "MYFUNC")
assert any(item["kind"] == "define" for item in expanded["origin_nodes"].values()), expanded
expanded_forward = traverse("Main", pick(expanded_main, "write", "B"), "forward")
assert any(edge["target"]["kind"] == "write" and edge["target"].get("name") == "A"
           for edge in expanded_forward["rows"])

real_files = ("src/rtl/alert.prg", "contrib/hbnf/calendar.prg", "utils/hbi18n/hbi18n.prg",
              "extras/hbxlsxml/tests/example2.prg")
real = [cli, "--state-dir", area / "real", "--project", core, "--profile", "representative"]


def real_query(*args):
    result = subprocess.run([*real, *args], capture_output=True, check=True, timeout=180)
    return json.loads(result.stdout)


real_query("init", "-I", "include", "-I", "contrib/hbxlsxml",
           *(part for file in real_files for part in ("--file", file)))
real_index = real_query("index")
real_expected = (("Alert", real_files[0], "CMESSAGE"), ("JDOY", real_files[1], "NYEAR"),
                 ("HBRawVersion", real_files[2], None), ("Main", real_files[3], None))
real_results = []
for name, unit, formal in real_expected:
    result = real_query("value-flow", "--name", name, "--unit", unit, "--limit", "100")
    if result["state"] == "current":
        assert result["rows"], (name, result)
        if formal:
            assert pick(result, "formal", formal)
    else:
        assert result["state"] == "unknown_symbol", result
    real_results.append(dict(unit=unit, routine=name, status=result["state"], nodes=result["observed"],
                             missing=result.get("gaps_observed"), diagnostics=result["diagnostics"]))


print(json.dumps(dict(index_ms=cold, warm_update_ms=warm_ms, leaf_update_ms=update_ms,
                      query_samples=queries, startup_samples_ms=startup,
                      state_bytes=sum(p.stat().st_size for p in state.rglob("*") if p.is_file()),
                      first_snapshot=first["snapshot"], leaf_update=updated["summary"],
                      build_relationships_ms=dict(main=linked_forward["build_relationship_ms"],
                                                  middle=leaf_link["build_relationship_ms"]),
                      real=dict(index=real_index["summary"], cases=real_results),
                      primary_path=[dict(source=e["source"]["kind"], target=e["target"]["kind"],
                                         relation=e["relation"], state=e["state"]) for e in primary_path],
                      cases=["independent", "nested", "same_line", "CH", "overwrite", "branches_loops",
                             "dead", "binding", "callback", "recursion", "missing", "gc3", "two_callers",
                             "client", "history", "clean_comparison", "ambiguous_binding", "CH_three_units"]), indent=2))
