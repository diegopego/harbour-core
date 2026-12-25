"""Consultar vínculos, acessos e origens por unidade e perfil."""
import argparse
import json
from pathlib import Path
import sys

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "09-local-bindings"))
from bindings import integrity, query as native_query, result


def inherited_query(data, unit, profile, mode, *values):
    answer = native_query(data, unit, profile, mode, *values)
    if coverage := answer.get("coverage"):
        coverage["scope"] = "PARÂMETROS, LOCAL, STATIC e acessos observados em geração de código"
    return answer


def query(data, unit, profile, mode, *values):
    if mode not in ("declaration", "line"):
        return inherited_query(data, unit, profile, mode, *values)
    case = next((row for row in data["cases"] if (row["unit"], row["profile"]) == (unit, profile)), None)
    if case is None:
        return result("perfil_ausente", unit=unit, profile=profile)
    context = {key: case[key] for key in ("unit", "profile", "revision")}
    if case.get("integrity") != integrity(case):
        return result("dados_incompletos_ou_evento_removido", **context)
    if not case["valid"]:
        return result("unidade_invalida_ou_sem_paridade", **context)
    if mode == "declaration":
        identifier, = values
        answer = inherited_query(data, unit, profile, "uses", identifier)
        if answer["status"] == "observado":
            owners = {row["id"]: row["registered_name"] for row in case["functions"] if row["accepted"]}
            groups = {}
            for row in answer["uses"]:
                groups.setdefault(owners[row["function"]], []).append(row["sequence"])
            answer["uses_by_function"] = groups
        return answer
    path, revision, line = values
    meta = case["files"].get(path)
    if meta is None:
        return result("arquivo_fora_do_perfil", **context)
    if meta["sha256"] != revision:
        return result("revisao_errada", **context, expected=meta["sha256"])
    rows = []
    for kind, records in (("declaration", case["declarations"]), ("use", case["uses"])):
        for record in records:
            if any((origin := part["origin"]) and origin["path"] == path and origin["line"] == line
                   for part in record["origin"]["fragments"]):
                rows.append({"kind": kind, "record": record})
    return result(None if rows else "cobertura_incompleta_sem_correspondencia", **context,
                  path=path, line=line, matches=rows, exhaustive=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=LAB / "results/observations.json")
    parser.add_argument("unit")
    parser.add_argument("profile")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("declaration").add_argument("identifier", type=lambda value: int(value) if value.isdigit() else value)
    modes.add_parser("use").add_argument("sequence", type=int)
    for mode in ("inverse", "line"):
        position = modes.add_parser(mode)
        position.add_argument("path")
        position.add_argument("sha256")
        if mode == "line":
            position.add_argument("line", type=int)
        else:
            position.add_argument("start", type=int)
            position.add_argument("end", type=int)
    args = vars(parser.parse_args())
    source, unit, profile, mode = (args.pop(key) for key in ("data", "unit", "profile", "mode"))
    try:
        answer = query(json.loads(source.read_bytes()), unit, profile, mode, *args.values())
    except (OSError, ValueError, KeyError, TypeError, StopIteration):
        answer = result("dados_incompletos")
    print(json.dumps(answer, ensure_ascii=False, separators=(",", ":")))
    return 2 if answer["status"] == "insuficiente" else 0


if __name__ == "__main__":
    raise SystemExit(main())
