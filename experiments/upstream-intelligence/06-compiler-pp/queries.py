"""Consultas sobre um perfil processado e com referência nativa suficiente."""
import argparse

from collect import compare
from coverage_query import direct, inverse


def assess(index, label, mode, *values):
    case = index["cases"].get(label)
    if case is None:
        return {"status": "insuficiente", "reason": "unidade_ou_perfil_ausente"}
    if case["status"]:
        return {"status": "insuficiente", "reason": "falha_de_processamento",
                "process_status": case["status"]}
    native = index["native"].get(label)
    if native is None or not case["equivalence"] or not compare(case["records"], native)["same_sequence"]:
        return {"status": "insuficiente", "reason": "paridade_insuficiente"}
    if mode == "direct":
        answer = direct({label: case}, label, *values)
    else:
        answer = inverse({label: case}, *values, label=label)["configurations"][label]
    return {"configuration_id": case["configuration_id"], **answer}


def query_args(args):
    parser = argparse.ArgumentParser(prog="reproduce.sh query")
    commands = parser.add_subparsers(dest="mode", required=True)
    get = commands.add_parser("direct")
    get.add_argument("profile")
    get.add_argument("sequence", type=int)
    rev = commands.add_parser("inverse")
    rev.add_argument("profile")
    rev.add_argument("path")
    rev.add_argument("sha256")
    rev.add_argument("start", type=int)
    rev.add_argument("end", type=int)
    options = vars(parser.parse_args(args))
    mode, profile = options.pop("mode"), options.pop("profile")
    return profile, mode, *options.values()
