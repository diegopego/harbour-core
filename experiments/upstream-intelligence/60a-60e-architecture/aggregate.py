"""Summarize the recorded workflow and query samples without tail estimates."""
import json
from pathlib import Path
from statistics import median
import sys


def rounded(values):
    return round(median(values), 3)


def aggregate(raw):
    result = {}
    for variant, samples in raw["samples"].items():
        phases = [sample["phases"] for sample in samples]
        summary = {}
        for phase in phases[0]:
            if phase == "queries":
                continue
            records = [row[phase] for row in phases]
            entry = {key: rounded([row[key] for row in records])
                     for key in ("build_ms", "build_cpu_ms", "workflow_ms", "first_end_to_end_ms",
                                 "receipt_ms", "persist_ms", "transport_bytes", "analysis_disk_bytes",
                                 "collected") if key in records[0]}
            entry["compiled"] = [len(row["compiled"]) for row in records]
            if "acquisition" in records[0]:
                entry["acquisition_ms"] = rounded([row["acquisition"]["ms"] for row in records])
                entry["acquisition_rss_kib"] = rounded([row["acquisition"]["rss_kib"] for row in records])
            summary[phase] = entry
        if "queries" in phases[0]:
            summary["queries"] = {}
            for mode in phases[0]["queries"]:
                trials = [row["queries"][mode]["samples"] for row in phases]
                summary["queries"][mode] = {
                    "milliseconds": {count: rounded([sum(row["ms"] for row in trial[:count])
                                                     for trial in trials]) for count in (1, 10, 100)},
                    "median_peak_rss_kib": rounded([max(row["rss_kib"] for row in trial) for trial in trials]),
                    "median_100_response_bytes": rounded([sum(row["bytes"] for row in trial) for trial in trials]),
                }
        result[variant] = summary
    return {"machine": raw["machine"], "samples": {v: len(s) for v, s in raw["samples"].items()},
            "medians": result}


if __name__ == "__main__":
    print(json.dumps(aggregate(json.loads(Path(sys.argv[1]).read_text())), indent=2))
