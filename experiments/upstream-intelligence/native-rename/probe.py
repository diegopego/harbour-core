"""Measure where the installed compiler's observed links stop."""
import hashlib
import json
from pathlib import Path
import secrets
import subprocess
import sys
from time import perf_counter

area, prefix = (Path(value).resolve() for value in sys.argv[1:3])
enumerator_hook = sys.argv[3:] == ["--enumerator-hook"]
project = area / "project"
project.mkdir()
source = project / "probe.prg"
name = "N" + secrets.token_hex(5)
body = (f"FUNCTION Retained( {name} AS NUMERIC )\n"
        f"   RETURN {name}\n\n"
        f"FUNCTION Folded( {name} AS NUMERIC )\n"
        f"   RETURN IIf( .T., 42, {name} )\n\n"
        f"FUNCTION Missing( {name} AS NUMERIC )\n"
        f"   RETURN 42\n\n"
        f"FUNCTION Enumerator()\n"
        f"   LOCAL {name}\n"
        f"   FOR EACH {name} IN {{ 1, 2 }}\n"
        f"   NEXT\n"
        f"   RETURN NIL\n\n"
        "FUNCTION SwapLinks( NativeLeft, NativeRght )\n"
        "   RETURN NativeLeft - NativeRght\n\n"
        "#define ReservedRename NativeExpansion\n"
        "FUNCTION Preprocessed( OriginalParam )\n"
        "   RETURN OriginalParam\n")
source.write_bytes(body.encode())
before = source.read_bytes()
cli = [prefix / "bin/hbci", "--project", project, "--state-dir", area / "state"]


def query(profile, *args):
    result = subprocess.run([*cli, "--profile", profile, *args], cwd=area,
                            capture_output=True, timeout=120)
    return result.returncode, json.loads(result.stdout)


cases = {}
for warnings in ("1", "3"):
    setup, indexed = (query(warnings, *args) for args in
                      (("init", "--file", source.name, "--warnings", warnings), ("index",)))
    assert setup[0] == indexed[0] == 0 and indexed[1]["summary"]["accepted"] == 1
    locations = [[source.name, str(line), str(body.splitlines()[line - 1].index(name) + 1)]
                 for line in (1, 4, 7, 11)]
    result = []
    for location in locations:
        status, declaration = query(warnings, "declared-type", "--at", *location)
        expected = "absent" if location[1] == "11" else "explicit"
        assert status == 0 and declaration["resolution"] == expected, declaration
        status, links = query(warnings, "references", "--at", *location)
        assert status == 0, links
        result.append(dict(declared=declaration, references=links))
    blocked = query(warnings, "rename", "--at", *locations[0], "--to", "ProposedName")
    assert blocked[1]["rule"] == "authority.rebinding", blocked
    assert [len(row["references"]["rows"]) for row in result] == [1, 0, 0, int(enumerator_hook)], result
    cases[warnings] = dict(cases=result, blocked=blocked)
# Use the actual installed compiler and the direct profile recipe with a
# disposable bind over the original path. This tests the insufficient
# criterion of successful compilation. It emits no user-facing patch.
release = (prefix / "lib/hbci/current").resolve()
sys.path.insert(0, str(release))
from live import command, recipe
from transport import decode

config = dict(recipe(area, source, [], [], 0, installation=release, cwd=project), warnings=1)
needle = f"LOCAL {name}".encode()
start = before.index(needle) + len(b"LOCAL ")
disposable = area / "candidate.prg"
disposable.write_bytes(before[:start] + b"LongerCandidateName" + before[start + len(name):])
neutral = area / "neutral.prg"
neutral.write_bytes(before)
swapped = area / "swapped.prg"
swapped.write_bytes(before.replace(b"RETURN NativeLeft - NativeRght",
                                   b"RETURN NativeRght - NativeLeft", 1))
activated = area / "activated.prg"
assert before.count(b"OriginalParam") == 2
activated.write_bytes(before.replace(b"OriginalParam", b"ReservedRename"))


def hashes(folder):
    return {str(file.relative_to(folder)): hashlib.sha256(file.read_bytes()).hexdigest()
            for file in folder.rglob("*") if file.is_file()}


state_before = hashes(area / "state")
project_before = hashes(project)


def compile_input(label, overlay=None, *, observe=True):
    products = area / label
    products.mkdir()
    events = area / (label + ".tsv")
    argv = command(config, config["compiler"]["path"], products)
    mounts = ["bwrap", "--ro-bind", "/", "/", "--bind", str(area), str(area)]
    if overlay:
        mounts += ["--ro-bind", str(overlay), str(source)]
    started = perf_counter()
    env = dict(config["environment"], TMPDIR=str(products))
    if observe:
        env.update(UP18B_RUN="a" * 32, UP18B_EVENTS=str(events))
    process = subprocess.run([*mounts, "--", *argv], cwd=project, capture_output=True,
                             env=env, timeout=60)
    assert process.returncode == 0, process.stderr
    stream = events.read_bytes().splitlines() if observe else []
    return dict(ms=round((perf_counter() - started) * 1000, 3),
                products={file.name: hashlib.sha256(file.read_bytes()).hexdigest()
                          for file in products.iterdir()},
                compiler_status=process.returncode,
                stderr=process.stderr.decode(),
                stream=stream)


baseline = compile_input("baseline")
unchanged = compile_input("unchanged", neutral)
candidate = compile_input("candidate", disposable)
assert baseline["products"] == unchanged["products"]
assert baseline["stderr"] == unchanged["stderr"]
assert baseline["products"]["probe.c"] != candidate["products"]["probe.c"]
assert "W0001" in candidate["stderr"] and "W0001" not in baseline["stderr"]

offset = before.index(f"FOR EACH {name}".encode()) + len(b"FOR EACH ")
rows = [row.split(b"\t") for row in baseline["stream"]]
enum_token, = [row[1] for row in rows if row[0] == b"token" and row[3] == str(offset).encode()]
has_expression = any(row[0] == b"expr" and row[3] == enum_token for row in rows)
assert has_expression == enumerator_hook
if enumerator_hook:
    # The separately built official compiler performs the baseline compile
    # against the same logical path and bytes.
    observed = config["compiler"]
    config["compiler"] = json.loads((release / "build/build.json").read_text())["binaries"]["reference"]
    try:
        reference = compile_input("official", neutral, observe=False)
    finally:
        config["compiler"] = observed
    assert reference["products"] == baseline["products"]
    assert reference["stderr"] == baseline["stderr"]
    off = compile_input("observer-off", neutral, observe=False)
    assert off["products"] == reference["products"] and off["stderr"] == reference["stderr"]
assert source.read_bytes() == before
def links(run):
    data = decode(b"\n".join(run["stream"]) + b"\n", "a" * 32, config, 0)
    rows = [row for row in data["references"] if row["line"] == 17]
    return sorted((row["start"], data["declarations"][row["identity"]]["start"], row["access"])
                  for row in rows)


before_links = links(baseline)
assert before_links == links(unchanged)
swapped_result = compile_input("swapped", swapped)
after_links = links(swapped_result)
assert len(before_links) == len(after_links) == 2
assert [row[0] for row in before_links] == [row[0] for row in after_links]
assert [row[1] for row in before_links] == [row[1] for row in reversed(after_links)]
pp_result = compile_input("activated", activated)
expansions = [sum(row.startswith(b"pp-expand\t") for row in run["stream"])
              for run in (baseline, pp_result)]
assert expansions[1] > expansions[0]
assert b"NativeExpansion" in (area / "activated/probe.ppo").read_bytes()
assert project_before == hashes(project)
assert state_before == hashes(area / "state")
for run in (baseline, unchanged, candidate, swapped_result, pp_result):
    del run["stream"]
print(json.dumps(dict(profiles=cases, unchecked_candidate=dict(
    baseline=baseline, unchanged=unchanged, candidate=candidate,
    foreach_token=enum_token.decode(), foreach_expr_observed=has_expression),
    equal_count_changed_targets=dict(baseline=before_links, candidate=after_links,
                                     compilation=swapped_result),
    activated_preprocessor=dict(expansions=expansions, compilation=pp_result),
    project_intact=True, index_intact=True, enumerator_hook=enumerator_hook),
    ensure_ascii=False))
