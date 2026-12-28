"""Isolate traversal from JSON validation and build measurements."""
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import json
import sys

import ledger  # configure the same runtime search path as the coordinator
from dispatch import paths

trace = json.loads(Path(sys.argv[1]).read_text())
events = trace["events"]
expected = paths(events)
assert len(expected) == 14
cost = []
for _ in range(12):
    start = perf_counter_ns()
    result = paths(events)
    cost.append((perf_counter_ns() - start) / 1e6)
    assert result == expected
print(json.dumps(dict(unit="ms", traversal=cost, median=median(cost), events=len(events), paths=len(expected))))
