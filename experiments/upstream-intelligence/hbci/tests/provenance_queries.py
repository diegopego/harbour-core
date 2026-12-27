"""Scripted acceptance of the installed path interface in fresh processes."""
import json
from pathlib import Path
import resource
import statistics
import subprocess
import sys
from time import perf_counter

area, cli = map(Path, sys.argv[1:])
project = area / "project"
project.mkdir()
unit = project / "reserved.prg"
unit.write_text("""FUNCTION Reserved()
   RETURN {|| {|| ReservedLeaf() + ReservedLeaf() } }

STATIC FUNCTION ReservedLeaf()
   RETURN 12
""")


def invoke(*args, profile="primary"):
    started = perf_counter()
    result = subprocess.run([cli, "--state-dir", area / "state", "--project", project,
                             "--profile", profile, *map(str, args)],
                            check=True, capture_output=True, timeout=30)
    return json.loads(result.stdout), round((perf_counter() - started) * 1000, 3), len(result.stdout)


invoke("init", "--file", unit.name, "--mode", 0)
first, cold, _ = invoke("index")
second, reused, _ = invoke("update")
assert first["snapshot"] == second["snapshot"]
page, _, _ = invoke("path", "--name", "ReservedLeaf", "--limit", 1)
assert (page["schema"], page["version"], page["state"]) == ("hbci.path", 1, "current")
assert page["observed"] == 2 and page["next_offset"] == 1
tail, _, _ = invoke("path", "--name", "ReservedLeaf", "--limit", 1, "--offset", page["next_offset"],
                    "--expect-snapshot", page["snapshot"])
assert tail["observed"] == 2 and tail["next_offset"] is None
rows = page["rows"] + tail["rows"]
assert len({row["id"] for row in rows}) == 2
for item in rows:
    _, line, column, *_ = item["site"]
    there, _, _ = invoke("path", "--at", unit.name, line, column)
    by_id, _, _ = invoke("path", "--id", item["id"])
    assert there["rows"] == by_id["rows"] == [item], (there["rows"], by_id["rows"], item)
    assert item["pcode_final"][0]["block"]["offset"] in (0, 5)
identity = rows[0]["id"]
invoke("init", "--file", unit.name, "--mode", 3, profile="other")
invoke("index", profile="other")
mismatch, _, _ = invoke("path", "--id", identity, profile="other")
assert mismatch["state"] == "profile_mismatch" and not mismatch["rows"], mismatch
samples = [invoke("path", "--id", identity)[1:] for _ in range(20)]
unit.write_text(unit.read_text().replace("RETURN 12", "RETURN 13"))
stale, _, _ = invoke("path", "--id", identity)
assert stale["state"] == "stale" and not stale["rows"]
historical, _, _ = invoke("path", "--id", identity, "--snapshot", page["snapshot"])
assert historical["state"] == "historical" and historical["rows"] == [rows[0]]
invoke("update")
current, _, _ = invoke("path", "--name", "ReservedLeaf")
assert [row["id"] for row in current["rows"]] != [row["id"] for row in rows]
disk = sum(file.stat().st_size for file in (area / "state").rglob("*") if file.is_file())
print(json.dumps(dict(
    snapshots=[page["snapshot"], current["snapshot"]], offsets=[0, 1], states=[
        page["state"], mismatch["state"], stale["state"], historical["state"], current["state"]],
    command_ms=dict(cold=cold, reused=reused, query_samples=[ms for ms, _ in samples],
                    query_p50=statistics.median(ms for ms, _ in samples)),
    response_bytes=sorted({size for _, size in samples}), children_peak_rss_kib=resource.getrusage(
        resource.RUSAGE_CHILDREN).ru_maxrss, state_file_bytes=disk), indent=2))
