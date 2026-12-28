"""Compact the two successful reproductions. Keep the full streams private."""
from collections import Counter
import json
from pathlib import Path
import sys


def records(path):
    stream = path.read_text().strip()
    while stream:
        item, end = json.JSONDecoder().raw_decode(stream)
        if isinstance(item, dict):
            yield item
        stream = stream[end:].lstrip()


def summary(current, history):
    old, = (doc for doc in history if "integrity" in doc and "all" in doc)
    calls, = (doc for doc in history if {"cold_ms","warm_ms","summary"} <= doc.keys())
    suites = old["all"]
    runtime = suites["runtime"]
    vm = runtime["observed_vm"]
    batch = suites["contrib"]["result"]["batch"]
    scale = suites["regression"]["scale"]
    recipes = {k:v["status"] for k,v in suites["cumulative"]["recipes"].items()}
    assert len(recipes) == 18 and batch["projects"] == 74
    assert scale["core"]["accepted"] == calls["summary"]["accepted"] == 112
    assert scale["rtl"]["accepted"] == 74
    assert not old["adoption"]["mismatches"]
    legacy = current["legacy"]
    return dict(integrity=old["integrity"], recipes=recipes,
        scale={k:scale[k] for k in ("m19","rtl","core")},
        contrib=Counter(row["state"] for row in batch["rows"]),
        descriptors=[[row["path"],row["state"],row.get("reason")] for row in batch["rows"]],
        suites={k:list(suites[k]["results"]) for k in ("semantics","pp","pp-review")},
        link=list(runtime["modes"]), vm=dict(session=vm["session"], hrb=list(vm["virtual_programs"]),
            sends=len(vm["dispatch_paths"]), mutations=runtime["mutation_results"]),
        storage=old["storage"]["after"]["integrity"], recovery=old["candidate"]["integrity"],
        rollback=old["compatibility"]["rollback"], distribution=old["distribution"]["repeatable_manifest"],
        adoption={k:old["adoption"][k] for k in ("query_count","mismatches")},
        core_calls={k:calls[k] for k in ("cold_ms","warm_ms","summary")},
        legacy_client=dict(release=legacy["version"]["release"], controls=legacy["controls"],
            positions={k:v["observed"] for k,v in legacy["core"].items()}, headers=legacy["headers"]))


if __name__ == "__main__":
    current, historical, directory = map(Path, sys.argv[1:])
    results = json.loads(current.read_text())
    report = summary(results, list(records(historical)))
    directory.mkdir(exist_ok=True)
    for name, data in (("class", results["classify"]), ("migration", results["migrate"]),
                       ("levels", results["levels"]), ("regression", report)):
        with (directory / (name+".json")).open("x") as out:
            print(json.dumps(data, ensure_ascii=False, indent=2), file=out)
