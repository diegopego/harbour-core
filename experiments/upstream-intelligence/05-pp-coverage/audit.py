"""Compare two full reproductions and check the compact published records."""
import json
from pathlib import Path
import sys

from collect import sha256


def encode(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def fixture_index(index):
    return {section: {label: case for label, case in values.items() if label != "core"}
            for section, values in index.items()}


def core_sample(core):
    sample = {}
    for row in core["records"]:
        key = row["reason"] or "exact"
        sample.setdefault(key, row)
    return {name: value for name, value in core.items() if name not in ("records", "input_ranges")} | {
        "sample_by_reason": sample,
        "physical_ranges": sum(map(len, core["input_ranges"].values())),
    }


def artifacts(first, second):
    if first != second:
        raise SystemExit("As duas reproduções divergem.")
    measured = json.loads(first)
    index = measured["index"]
    report = {**measured["report"], "core": core_sample(index["cases"]["core"])}
    index_bytes = encode(fixture_index(index))
    report_bytes = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    repeat = {"runs": 2, "identical": True, "full_reproduction_sha256": sha256(first),
              "full_reproduction_bytes": len(first), "fixture_index_sha256": sha256(index_bytes),
              "report_sha256": sha256(report_bytes)}
    return {"index.json": index_bytes, "observations.json": report_bytes, "repeat.json": encode(repeat)}


if __name__ == "__main__":
    one, two, destination = map(Path, sys.argv[1:4])
    for name, data in artifacts(one.read_bytes(), two.read_bytes()).items():
        target = destination / name
        if sys.argv[4:] == ["--record"]:
            target.write_bytes(data)
        elif target.read_bytes() != data:
            raise SystemExit(f"Resultado publicado divergente em {name}.")
    print("Duas execuções idênticas. Índice, observações e manifesto conferidos.")
