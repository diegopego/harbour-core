#!/usr/bin/env python3
"""Consulta local em JSON para uma unidade, perfil e revisão observados."""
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


def query(data, unit, profile, revision, mode, *args):
    case = next((row for row in data["cases"] if (row["unit"], row["profile"]) == (unit, profile)), None)
    if case is None:
        return answer("perfil_ausente", unit=unit, profile=profile)
    context = {key: case[key] for key in ("unit", "profile", "revision")}
    if revision and case["revision"] != revision:
        return answer("revisao_errada", **context)
    if case.get("integrity") != seal(case):
        return answer("dados_incompletos_ou_evento_removido", **context)
    if not case["valid"]:
        return answer("unidade_invalida_ou_sem_paridade", **context, diagnostic=case["runs"]["A"]["diagnostic"])
    native = case["native"]
    context["coverage"] = "ocorrencias e geradores observados"
    if mode in ("block", "block-line"):
        value, = args
        blocks = [row for row in native["block"] if (row["id"] == value if mode == "block" else
                  any(part["path"] == unit and part["line"] == value for part in row["origin"]["sites"]))]
        if not blocks:
            return answer("bloco_sem_evidencia", **context)
        ids = {row["id"] for row in blocks}
        frames = [row for row in native["frame"] if row["block"] in ids]
        frame_ids = {row["id"] for row in frames}
        use_rows = [row for row in case["uses"] if row.get("block") in ids]
        event_ids = {event for use in use_rows for event in use.get("selections", [])}
        selected = [row for row in native["resolve"] if row["event"] in event_ids]
        captures = [row for row in native["capture"] if row["frame"] in frame_ids or
                    any(event["capture"] == row["id"] for event in selected)]
        capture_ids = {row["id"] for row in captures}
        return answer(**context, blocks=blocks, frames=frames, uses=use_rows, selections=selected,
                      dispositions=[row for row in native["disposition"] if row["frame"] in frame_ids],
                      captures=captures, capture_table=[row for row in native["table"] if row["capture"] in capture_ids],
                      declarations=[row for row in case["declarations"] if row.get("block") in ids or
                                    row["id"] in {use["declaration"] for use in use_rows}])
    if mode == "at":
        line, column, *path_arg = args
        path = (path_arg[0] if path_arg else None) or unit
        if path not in case["files"]:
            return answer("arquivo_fora_do_perfil", **context, path=path)
        items = []
        for kind in ("declarations", "uses"):
            for row in case[kind]:
                if any(site["path"] == path and site["line"] == line and
                       site["column"] <= column < site["column"] + site["range"][1] - site["range"][0]
                       for site in row["origin"]["sites"]):
                    items.append(dict(kind=kind, **row))
        reason = None if items else "posicao_sem_evidencia"
        if items and all(row["kind"] == "uses" and row["declaration"] is None for row in items):
            reason = "vinculo_sem_evidencia"
        return answer(reason, **context, matches=items)
    if mode == "uses":
        identifier, = args
        declaration = next((row for row in case["declarations"] if row["id"] == identifier and row["eligible"]), None)
        if declaration is None:
            return answer("declaracao_sem_evidencia", **context)
        rows = [row for row in case["uses"] if row["declaration"] == identifier]
        return answer(**context, declaration=declaration, inside=[row for row in rows if row.get("block")],
                      outside=[row for row in rows if not row.get("block")])
    raise ValueError(mode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--revision")
    parser.add_argument("unit")
    parser.add_argument("profile")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("block").add_argument("block", type=int)
    modes.add_parser("block-line").add_argument("line", type=int)
    at = modes.add_parser("at")
    at.add_argument("line", type=int)
    at.add_argument("column", type=int)
    at.add_argument("--file")
    modes.add_parser("uses").add_argument("declaration")
    args = vars(parser.parse_args())
    source, unit, profile, revision, mode = (args.pop(key) for key in ("data", "unit", "profile", "revision", "mode"))
    try:
        result = query(json.loads(source.read_bytes()), unit, profile, revision, mode, *args.values())
    except (OSError, ValueError, KeyError, TypeError):
        result = answer("dados_incompletos")
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 2 if result["reason"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
