"""Reduce the unchanged 8B harness to per-run totals. Read JSON on stdin."""
import json
import sys

bench = json.load(sys.stdin)
out = {"machine": bench["machine"], "samples": {}}
for variant, runs in bench["samples"].items():
    samples = out["samples"][variant] = []
    for run in runs:
        phases = run["phases"]
        data = {name: round(stage["workflow_ms"], 3)
                for name, stage in phases.items() if name != "queries"}
        summary = dict(workflow_ms=data, setup=run["setup"], cold=phases["cold"])
        for label, batch in phases.get("queries", {}).items():
            series = batch["samples"]
            assert len(series) == 100
            # The 0-query baseline excludes the first answer from the cold phase.
            summary[label] = [dict(n=n, ms=round(sum(r["ms"] for r in series[:n]), 3),
                                   bytes=sum(r["bytes"] for r in series[:n]),
                                   peak_kib=max((r["rss_kib"] for r in series[:n]), default=None))
                              for n in (0, 1, 10, 100)]
        samples.append(summary)
json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
print()
