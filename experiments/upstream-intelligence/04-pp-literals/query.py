"""Read the observed occurrence records without reopening the sources."""
import argparse
import json
from pathlib import Path


def configurations(results):
    return {**results["matrix"], "twice": results["twice"], "memory": results["memory"]}


def inverse(cases, path, sha256, start, end):
    key = {"path": path, "sha256": sha256, "range": [start, end]}
    covered = {}
    for label, case in cases.items():
        if case["files_read"].get(path) != sha256:
            continue
        sequences = [row["seq"] for row in case["modes"]["literal"]["occurrences"]
                     if row["origin"] == key]
        covered[label] = {"unit": case["unit"], "profile": case["profile"],
                          "count": len(sequences), "sequences": sequences}
    return {"physical_key": key, "covered": covered,
            "outside_coverage": sorted(set(cases) - set(covered)),
            "other_configurations": "Unidades, perfis ou revisões ausentes dos dados não foram medidos."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    direct = commands.add_parser("direct")
    direct.add_argument("case")
    direct.add_argument("seq", type=int)
    reverse = commands.add_parser("inverse")
    reverse.add_argument("path")
    reverse.add_argument("sha256")
    reverse.add_argument("start", type=int)
    reverse.add_argument("end", type=int)
    args = parser.parse_args()
    cases = configurations(json.loads(args.results.read_bytes()))
    if args.command == "inverse":
        if not 0 <= args.start < args.end:
            parser.error("use um intervalo em bytes [início, fim) com início < fim")
        result = inverse(cases, args.path, args.sha256, args.start, args.end)
    else:
        case = cases.get(args.case)
        if case is None:
            parser.error("configuração fora dos dados")
        rows = case["modes"]["literal"]["occurrences"]
        row = next((row for row in rows if row["seq"] == args.seq), None)
        if row is None:
            parser.error("sequência fora das ocorrências avaliadas")
        result = {"case": args.case, "unit": case["unit"], "profile": case["profile"], **row}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
