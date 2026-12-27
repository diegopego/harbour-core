"""Measure installed call graph construction across the official Make Core profile."""
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

area, cli, root = map(Path, sys.argv[1:])
state = area / "state"
prefix = [cli, "--project", root, "--state-dir", state, "--profile", "core-calls"]


def invoke(*args):
    started = perf_counter()
    result = subprocess.run([*prefix, *args], capture_output=True, check=True, timeout=180)
    return json.loads(result.stdout), round((perf_counter() - started) * 1000, 3), len(result.stdout)


invoke("init", "--make", "core")
cold, cold_ms, _ = invoke("index")
warm, warm_ms, _ = invoke("update")
assert cold["summary"]["accepted"] == 112 and cold["summary"]["collected"] == 112, cold
assert warm["summary"]["reused"] == 112 and warm["snapshot"] == cold["snapshot"], warm

measurements = {}
for direction in ("callees", "impact"):
    samples = []
    for _ in range(8):
        answer, elapsed, size = invoke("call-graph", "--direction", direction, "--name", "Alert", "--depth", "5")
        assert answer["state"] == "current" and answer["observed"] > 0, answer
        samples.append(dict(process_ms=elapsed, graph_ms=answer["graph_ms"], traversal_ms=answer["traversal_ms"],
                            query_peak_rss_kib=answer["process_peak_rss_kib"], response_bytes=size))
    measurements[direction] = dict(relationships=answer["observed"], truncated=answer["truncated"], samples=samples)
print(json.dumps(dict(cold_ms=cold_ms, warm_ms=warm_ms, summary=cold["summary"],
                      queries=measurements, state_file_bytes=sum(p.stat().st_size for p in state.rglob("*")
                                                                if p.is_file())), indent=2))
