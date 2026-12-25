#!/usr/bin/env python3
"""Consulte em JSON os usos e destinos observados pelo Harbour."""
import argparse
import hashlib
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "results/observations.json"


def seal(case):
    payload = {key: value for key, value in case.items() if key != "integrity"}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def answer(reason=None, **payload):
    return dict(status="insuficiente" if reason else "observado", reason=reason, **payload)


def contains(origin, path, line, column):
    return any(point and point["path"] == path and point["line"] == line and
               point["column"] <= column < point["column"] + point["range"][1] - point["range"][0]
               for point in (part["origin"] for part in origin["fragments"]))


def groups(rows):
    return dict(chamadas=[r for r in rows if r["kind"] in ("expressao", "comando")],
                referencias=[r for r in rows if r["kind"] == "referencia"],
                demais=[r for r in rows if r["kind"] not in ("expressao", "comando", "referencia")])


def query(data, unit, profile, revision, mode, *args):
    if data.get("schema") != 1:
        return answer("dados_incompletos")
    case = next((row for row in data["cases"] if (row["unit"], row["profile"]) == (unit, profile)), None)
    if case is None:
        return answer("perfil_ausente", unit=unit, profile=profile)
    context = {key: case[key] for key in ("unit", "profile", "revision")}
    context["core"] = data["core"]
    if revision is not None and case["revision"] != revision:
        return answer("revisao_errada", **context)
    if case.get("integrity") != seal(case):
        return answer("dados_incompletos_ou_evento_removido", **context)
    if not case["valid"]:
        return answer("unidade_invalida_ou_sem_paridade", **context, diagnostic=case["runs"]["A"]["diagnostic"])
    declarations = {row["id"]: row for row in case["functions"]}
    if mode in ("at", "target"):
        line, column, file = args
        path = file or unit
        if path not in case["files"]:
            return answer("arquivo_fora_do_perfil", **context)
        rows = [r for r in case["uses"] if contains(r["origin"], path, line, column)]
        if not rows:
            return answer("posicao_sem_evidencia", **context)
        if mode == "target":
            rows = [dict(row, target=declarations.get(row["declaration"])) for row in rows]
        return answer(**context, **groups(rows))
    key, = args
    if mode == "uses" and key in declarations:
        return answer(**context, declaration=declarations[key],
                      **groups([row for row in case["uses"] if row["declaration"] == key]))
    if mode == "function" and key in declarations:
        return answer(**context, function=declarations[key],
                      **groups([row for row in case["uses"] if row["owner"] == key]))
    if mode == "block":
        block = next((row for row in case["blocks"] if row["id"] == key), None)
        if block:
            return answer(**context, block=block, **groups([r for r in case["uses"] if r["block"] == key]))
    return answer("id_sem_evidencia", **context)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default=DATA, type=Path)
    parser.add_argument("--revision")
    parser.add_argument("unit")
    parser.add_argument("profile")
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ("at", "target"):
        command = commands.add_parser(mode)
        command.add_argument("line", type=int)
        command.add_argument("column", type=int)
        command.add_argument("--file")
    for mode in ("uses", "function", "block"):
        commands.add_parser(mode).add_argument("id", type=int)
    args = vars(parser.parse_args())
    path, unit, profile, revision, mode = (args.pop(key) for key in ("data", "unit", "profile", "revision", "mode"))
    try:
        result = query(json.loads(path.read_bytes()), unit, profile, revision, mode, *args.values())
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        result = answer("dados_incompletos")
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 2 if result["reason"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
