#!/usr/bin/env python3
"""Consultar contribuições físicas nas declarações observadas."""
import argparse
import hashlib
import json
from pathlib import Path

from provenance import classification, fragments

DATA = Path(__file__).resolve().parent / "results/observations.json"


def digest(case):
    body = {key: value for key, value in case.items() if key != "integrity"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def insufficient(reason, **details):
    return {"status": "insuficiente", "reason": reason, **details}


def entries(case):
    nodes = case["nodes"]
    for row in case["registrations"]:
        if not row["accepted"]:
            continue
        parts = []
        if row["pp"]:
            parts = fragments(nodes, row["identity"], row["pp"]["value"].encode())
            if classification(parts) != row["classification"]:
                raise ValueError("classificação divergente")
            for fragment in parts:
                origin = fragment["origin"]
                if origin:
                    source = case["files"][origin["path"]]
                    start, end = origin["range"]
                    if (not 0 <= start < end <= source["bytes"] or source["sha256"] != origin["sha256"]
                            or end - start != len(bytes.fromhex(origin["hex"]))):
                        raise ValueError("coordenada divergente")
                fragment["chain"] = [
                    {"id": identifier, "operand": operand, **nodes[str(identifier)]}
                    for identifier, operand in fragment["chain"]
                ]
        yield {**row, "fragments": parts}


def query(data, unit, profile, mode, *values):
    try:
        return lookup(data, unit, profile, mode, *values)
    except (KeyError, TypeError, ValueError, AttributeError):
        return insufficient("dados_incompletos")


def lookup(data, unit, profile, mode, *values):
    if data["schema"] != 1:
        return insufficient("dados_incompletos")
    cases = [case for case in data["cases"] if (case["unit"], case["profile"]) == (unit, profile)]
    if not cases:
        return insufficient("unidade_ou_perfil_ausente")
    if len(cases) != 1 or cases[0]["integrity"] != digest(cases[0]):
        return insufficient("dados_incompletos")
    case, = cases
    context = {"unit": unit, "profile": profile, "revision": case["revision"]}
    if case["status"]:
        return insufficient("falha_de_compilacao", **context, process_status=case["status"])
    if not case["valid"] or not case["parity"]:
        return insufficient("paridade_insuficiente", **context)
    rows = list(entries(case))
    if mode == "declaration":
        identifier, = values
        row = next((row for row in rows if row["id"] == identifier), None)
        if row is None:
            return insufficient("id_aceito_ausente", **context)
        if row["classification"] in ("desconhecida", "parcial", "sintetica"):
            return insufficient(row["classification"], **context, declaration=row)
        return {**context, "status": "vinculos", "declaration": row}
    path, sha, start, end = values
    source = case["files"].get(path)
    if source is None:
        return insufficient("arquivo_ausente", **context)
    if sha != source["sha256"]:
        return insufficient("revisao_errada", **context)
    if not 0 <= start < end <= source["bytes"]:
        return insufficient("intervalo_invalido", **context)
    matches = []
    for row in rows:
        contributions = [part for part in row["fragments"] if part["origin"]
                         and part["origin"]["path"] == path
                         and part["origin"]["range"][0] < end and start < part["origin"]["range"][1]]
        if contributions:
            matches.append({"id": row["id"], "registered_name": row["registered_name"],
                            "contribution_count": len(contributions), "contributions": contributions})
    unknown = sum(row["classification"] in ("desconhecida", "parcial") and not row["synthetic"]
                  for row in rows)
    result = {**context, "declaration_count": len(matches),
              "contribution_count": sum(row["contribution_count"] for row in matches),
              "declarations": matches, "incomplete_explicit_declarations": unknown}
    if not matches and unknown:
        return insufficient("cobertura_fisica_parcial", **result)
    return {**result, "status": "vinculos" if matches else "zero_observado"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("unit")
    parser.add_argument("profile")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("declaration").add_argument("id", type=int)
    inverse = modes.add_parser("inverse")
    inverse.add_argument("path")
    inverse.add_argument("sha256")
    inverse.add_argument("start", type=int)
    inverse.add_argument("end", type=int)
    args = vars(parser.parse_args())
    path = args.pop("data")
    unit, profile, mode = (args.pop(key) for key in ("unit", "profile", "mode"))
    try:
        data = json.loads(path.read_bytes())
    except (OSError, ValueError):
        result = insufficient("dados_incompletos")
    else:
        result = query(data, unit, profile, mode, *args.values())
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 2 if result["status"] == "insuficiente" else 0


if __name__ == "__main__":
    raise SystemExit(main())
