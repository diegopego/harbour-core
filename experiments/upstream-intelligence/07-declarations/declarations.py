#!/usr/bin/env python3
"""Consultas ao recorte publicado, com respostas JSON."""
import argparse
import hashlib
import json
from pathlib import Path


DATA = Path(__file__).resolve().parent / "results/observations.json"


def registration_digest(case):
    content = [case[key] for key in ("unit", "profile", "configuration_id", "revision", "files",
                                     "function_adds", "registrations", "counts")]
    raw = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def insufficient(reason, **details):
    return {"status": "insuficiente", "reason": reason, **details}


def assess(data, unit, profile, mode, *values):
    try:
        return lookup(data, unit, profile, mode, *values)
    except (TypeError, KeyError, ValueError, AttributeError):
        return insufficient("dados_incompletos")


def lookup(data, unit, profile, mode, *values):
    if data["schema"] != 1:
        return insufficient("dados_incompletos")
    cases = [row for row in data["cases"] if (row["unit"], row["profile"]) == (unit, profile)]
    if not cases:
        return insufficient("unidade_ou_perfil_ausente")
    if len(cases) != 1:
        return insufficient("dados_incompletos")
    case = cases[0]
    if case["registration_sha256"] != registration_digest(case):
        return insufficient("dados_incompletos")
    context = {name: case[name] for name in ("unit", "profile", "configuration_id", "revision", "upstream")}
    if case["status"]:
        return insufficient("falha_de_compilacao", **context, process_status=case["status"])
    if not case["valid"] or not case["parity"]:
        return insufficient("paridade_insuficiente", **context)

    accepted = [row for row in case["registrations"] if row["accepted"]]
    added = {row["id"]: row for row in case["function_adds"]}
    result = {**context, "status": "vinculos"}

    def item(row):
        return {**row, "function_add": added.get(row["add_id"])}

    if mode == "list":
        return {**result, "registrations": [item(row) for row in accepted]}
    if mode == "name":
        name, = values
        matches = [row for row in accepted if row["registered_name"] == name.upper()]
        if len(matches) > 1:
            return insufficient("nome_ambiguo", **context, ids=[row["id"] for row in matches])
        if not matches:
            return {**result, "status": "zero_observado"}
        return {**result, "registration": item(matches[0])}
    if mode == "origin":
        identifier, = values
        row = next((row for row in accepted if row["id"] == identifier), None)
        if row is None:
            return insufficient("id_aceito_ausente", **context)
        if row["origin"] is None:
            return insufficient(row["reason"], **context, registration=item(row))
        return {**result, "registration": item(row)}
    path, sha, start, end = values
    source = case["files"].get(path)
    if source is None:
        return insufficient("arquivo_ausente", **context)
    if sha != source["sha256"]:
        return insufficient("revisao_errada", **context)
    if not 0 <= start < end <= source["bytes"]:
        return insufficient("intervalo_invalido", **context)
    matches = [item(row) for row in accepted if row["origin"] and
               (row["origin"]["path"], row["origin"]["sha256"], row["origin"]["range"]) ==
               (path, sha, [start, end])]
    unknown = sum(row["origin"] is None and not row["synthetic"] for row in accepted)
    if not matches and unknown:
        return insufficient("cobertura_fisica_parcial", **context, unknown_explicit=unknown)
    return {**result, "status": "vinculos" if matches else "zero_observado",
            "unknown_explicit": unknown, "registrations": matches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("unit")
    parser.add_argument("profile")
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("list")
    commands.add_parser("name").add_argument("name")
    commands.add_parser("origin").add_argument("id", type=int)
    inverse = commands.add_parser("inverse")
    inverse.add_argument("path")
    inverse.add_argument("sha256")
    inverse.add_argument("start", type=int)
    inverse.add_argument("end", type=int)
    args = vars(parser.parse_args())
    source = args.pop("data")
    unit, profile, mode = (args.pop(key) for key in ("unit", "profile", "mode"))
    try:
        data = json.loads(source.read_bytes())
    except (OSError, ValueError):
        result = insufficient("dados_incompletos")
    else:
        result = assess(data, unit, profile, mode, *args.values())
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 2 if result["status"] == "insuficiente" else 0


if __name__ == "__main__":
    raise SystemExit(main())
