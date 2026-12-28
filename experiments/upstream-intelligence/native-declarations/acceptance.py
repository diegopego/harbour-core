"""Generate new inputs after implementation freeze and use only installed entry points."""
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter

CORE = Path(__file__).resolve().parents[3]
AREA, CURRENT, PRIOR = (Path(value).resolve() for value in sys.argv[1:4])
HBMK = CORE / "bin/linux/gcc/hbmk2"
SEED = int(sys.argv[4])
randomizer = random.Random(SEED)
project = AREA / "project"
project.mkdir()
state = AREA / "state"
unit = project / "fresh.prg"
results = {}


def command(prefix, profile, *args, root=project, index=state):
    return [prefix / "bin/hbci", "--project", root, "--state-dir", index, "--profile", profile, *args]


def run(argv):
    started = perf_counter()
    result = subprocess.run(list(map(str, argv)), cwd=AREA, capture_output=True, timeout=120)
    assert result.returncode == 0, (argv, result.stderr.decode(), result.stdout.decode())
    payload = json.loads(result.stdout)
    return payload, round((perf_counter() - started) * 1000, 3)


def cli(profile, *args, prefix=CURRENT, **kwargs):
    return run(command(prefix, profile, *args, **kwargs))[0]


def unique():
    return "N" + f"{randomizer.getrandbits(40):010x}"


owners = [unique(), unique()]
parameter, local, variant, dimension = (unique() for _ in range(4))
types = ["NUMERIC", "DATE", "CHARACTER", "LOGICAL"]
randomizer.shuffle(types)
first_type, second_type, edited_type, header_type = types
header = project / "choice.ch"
header.write_text(f"#define LOCAL_KIND {header_type}\n")
blocks = [0, 1]
randomizer.shuffle(blocks)
blanks = [randomizer.randint(0, 4) for _ in range(2)]


def write(p_type, *, rename=None, move=0):
    source = ['#include "choice.ch"', *[""] * move]
    expected = []
    for idx in blocks:
        source += [""] * blanks[idx]
        owner = rename if idx == 0 and rename else owners[idx]
        written = p_type if idx == 0 else second_type
        param = f"FUNCTION {owner}( {parameter}" + (f" AS {written}" if written else "") + " )"
        locals_ = f"   LOCAL /* á界 AS DATE */ {local} AS LOCAL_KIND, {variant} AS ANYTYPE"
        dim = f"   LOCAL {dimension}[ 2 ] AS ARRAY OF NUMERIC"
        for line, row, name, typ, kind in (
            (len(source) + 1, param, parameter, written, "PARAMETER"),
            (len(source) + 2, locals_, local, header.read_text().split()[-1], "LOCAL"),
            (len(source) + 2, locals_, variant, "VARIANT", "LOCAL"),
            (len(source) + 3, dim, dimension, "NUMERIC_ARRAY", "LOCAL"),
        ):
            expected.append(dict(at=[unit.name, line, row.encode().index(name.encode()) + 1],
                                 token=f"AS_{typ}" if typ else None, owner=owner.upper(),
                                 name=name.upper(), kind=kind))
        source += [param, locals_, dim, f"   RETURN {{ {parameter}, {local}, {variant}, {dimension} }}"]
    unit.write_text("\n".join(source) + "\n")
    (AREA / "oracle.json").write_text(json.dumps(expected))
    return expected


def verify(profile, expected):
    found = []
    for entry in expected:
        response = cli(profile, "declared-type", "--at", *entry["at"], "--details")
        assert response["state"] == "current", response
        assert response["resolution"] == ("explicit" if entry["token"] else "absent"), response
        row, = response["rows"]
        assert all(row[key] == entry[key] for key in ("owner", "name", "kind")), (row, entry)
        assert row["declaration"]["token"] == entry["token"], (row, entry)
        assert row["site"][1:3] == entry["at"][1:], (row, entry)
        if row["name"] == local.upper():
            assert any(node.get("expansion") for node in row["type_origins"].values()), row
        assert cli(profile, "declared-type", "--id", row["id"])["rows"][0]["id"] == row["id"]
        found.append(row)
    assert len(set(r["id"] for r in found)) == len(found)
    return found


baseline = write(first_type)
for prefix, label in ((PRIOR, "abi10"), (CURRENT, "abi11")):
    profile = "timed"
    cli(profile, "init", "--file", unit.name, prefix=prefix, index=AREA / label)
    payload, elapsed = run(command(prefix, profile, "index", "--details", index=AREA / label))
    row, = payload["units"]
    assert payload["summary"]["accepted"] == 1, payload
    _, query_ms = run(command(prefix, profile, "symbols", index=AREA / label))
    results[label] = dict(update_ms=elapsed, compile_collect_ms=row["collect_ms"],
                          symbols_ms=query_ms, stream_bytes=row["stream_bytes"])
prior = subprocess.run(command(PRIOR, "timed", "declared-type", "--at", *map(str, baseline[0]["at"]),
                               index=AREA / "abi10"), cwd=AREA, capture_output=True)
assert prior.returncode and b"declared-type" in prior.stderr
assert cli("timed", "declared-type", "--at", *baseline[0]["at"],
           index=AREA / "abi10")["state"] == "stale"
assert cli("timed", "symbols", prefix=PRIOR, index=AREA / "abi10")["observed"] == len(baseline)
results["baseline_cli"] = "unknown command in ABI 10; prior installation still queries its own index"

for level in (1, 3):
    profile = f"w{level}"
    cli(profile, "init", "--file", unit.name, "--warnings", level)
    cli(profile, "index")
    rows = verify(profile, baseline)
    results[profile] = len(rows)
results["declared_type_ms"] = run(command(CURRENT, "w1", "declared-type", "--at", *baseline[0]["at"]))[1]
assert cli("w1", "declared-type", "--at", unit.name, 1, 1)["resolution"] == "unknown"

# An intentionally incorrect historical-looking answer sits beside the new source.
(project / "results").mkdir()
(project / "results/matrix.json").write_text('{"type":"WRONG","state":"explicit"}')
(project / "annotations.json").write_text('{"name":"DOES_NOT_EXIST","scope":"WRONG","type":"WRONG"}')
edited = write(edited_type)
assert cli("w1", "declared-type", "--id", rows[0]["id"])["state"] == "stale"
cli("w1", "update")
verify("w1", edited)
removed = write(None)
cli("w1", "update")
verify("w1", removed)
renamed = unique()
moved = write(first_type, rename=renamed, move=3)
cli("w1", "update")
verify("w1", moved)

header.write_text(f"#define LOCAL_KIND {edited_type}\n")
assert cli("w1", "declared-type", "--at", *moved[0]["at"])["state"] == "stale"
unchanged_prg = unit.read_bytes()
changed = write(first_type, rename=renamed, move=3)
assert unit.read_bytes() == unchanged_prg
cli("w1", "update")
verify("w1", changed)
cli("w1", "init", "--file", unit.name, "--warnings", 3, "--replace")
assert cli("w1", "declared-type", "--at", *changed[0]["at"])["state"] == "stale"
cli("w1", "update")
verify("w1", changed)

hbp = project / "app.hbp"
hbp.write_text(f"{unit.name}\n-w3\n")
cli("app", "init", "--hbp", hbp.name, "--hbmk2", HBMK, "--harbour-include", CORE / "include")
assert cli("app", "index", "--details")["summary"]["accepted"] == 1
verify("app", changed)
hbp.write_text(f"{unit.name}\n-w1\n")
assert cli("app", "declared-type", "--at", *changed[0]["at"])["state"] == "stale"
cli("app", "update")
verify("app", changed)

core_unit = "src/rtl/alert.prg"
cli("core-real", "init", "--file", core_unit, "-I", CORE / "include", root=CORE)
assert cli("core-real", "index", root=CORE)["summary"]["accepted"] == 1
symbols = cli("core-real", "symbols", "--unit", core_unit, root=CORE)["rows"]
core_local = next(row for row in symbols if row["kind"] == "LOCAL")
assert cli("core-real", "declared-type", "--id", core_local["id"], root=CORE)["resolution"] == "absent"

client = AREA / "client"
subprocess.run([HBMK, Path(__file__).with_name("client.prg"), f"-o{client}", "-gtcgi", "-quiet"],
               cwd=AREA, check=True, capture_output=True, timeout=90)
body, _ = run([client, CURRENT / "bin/hbci", project, state, "app", *changed[0]["at"]])
assert body["rows"][0]["declaration"]["token"] == changed[0]["token"]

common = project / "declaration.ch"
common.write_text("LOCAL shared AS NUMERIC\n")
for idx in range(2):
    (project / f"extra{idx}.prg").write_text(
        f'FUNCTION {unique()}()\n#include "{common.name}"\n   RETURN shared\n')
cli("conflict", "init", "--file", "extra0.prg", "--file", "extra1.prg")
assert cli("conflict", "index")["summary"]["accepted"] == 2
conflict = cli("conflict", "declared-type", "--at", common.name, 1, 7)
assert conflict["resolution"] == "conflict" and len(conflict["rows"]) == 2, conflict
results.update(seed=SEED, client="ok", hbp="ok", core="ok", conflict="ok",
               changes="tipo, ausência, dono, posições, CH, receita, perfil")
print(json.dumps(results))
