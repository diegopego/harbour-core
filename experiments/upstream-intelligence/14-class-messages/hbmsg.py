"""Consulte as evidências JSON publicadas de uma unidade e de um perfil."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "results/observations.json.gz"


def seal(case):
    raw = json.dumps({k: v for k, v in case.items() if k != "integrity"},
                     sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def contains(origin, path, line, column):
    return any(site["path"] == path and site["line"] == line
               and (column is None or site["column"] <= column <
                    site["column"] + site["range"][1] - site["range"][0])
               for part in origin["fragments"] if (site := part["origin"]))


def query(data, unit, profile, revision, mode, *args):
    context = dict(unit=unit, profile=profile)

    def reply(reason=None, **payload):
        return dict(status="insuficiente" if reason else "observado", reason=reason, **context, **payload)

    if data.get("schema") != 1:
        return reply("formato_incompativel")
    cases = [row for row in data["cases"] if (row["unit"], row["profile"]) == (unit, profile)]
    if len(cases) != 1:
        return reply("perfil_ausente_ou_ambiguo")
    case, = cases
    context["revision"] = case["revision"]
    if revision is not None and revision != case["revision"]:
        return reply("revisao_incompativel")
    if case.get("integrity") != seal(case):
        return reply("dados_incompletos_ou_alterados")
    if not case["valid"]:
        return reply("unidade_invalida_ou_sem_paridade")
    functions = {row["id"]: row for row in case["functions"]}
    if mode == "at":
        line, column, path = args
        path = path or unit
        if path not in case["files"]:
            return reply("arquivo_fora_do_perfil")
        messages = [m for m in case["messages"] if contains(m["origin"], path, line, column) or
                    any(r["origin"] and contains(r["origin"], path, line, column)
                        for op in m["operations"] for r in (op["receiver"],))]
        direct = [row for row in case["direct_calls"] if contains(row["origin"], path, line, column)]
        references = [row for row in case["references"] if contains(row["origin"], path, line, column)]
        control = case.get("dbedit_control") if path == unit and line == 97 else None
        return reply(None if messages or direct or references else "sem_evidencia_na_posicao",
                     messages=messages, direct_calls=direct, references=references, block_control=control)
    if mode == "method":
        class_name, selector = args
        classes = [c for c in case["classes"] if c["name"].upper() == class_name.upper()]
        if len(classes) != 1:
            return reply("classe_ausente_ou_ambigua", classes=classes)
        cls, = classes
        methods = [m for m in case["installations"] if m["class_owner"] == cls["owner"]
                   and m["method"] and m["method"].upper() == selector.upper()]
        observed = bool(methods) and all(m["implementation"] in functions for m in methods)
        return reply(None if observed else "cadeia_de_instalacao_insuficiente", class_construction=cls,
                     methods=methods, implementations=[functions[m["implementation"]] for m in methods
                                                        if m["implementation"] in functions])
    function, = args
    if function not in functions:
        return reply("funcao_fora_do_perfil")
    if mode == "function":
        matches = [m for m in case["messages"] if m["owner"] == function]
        return reply(None if matches else "sem_envios_observados", function=functions[function], messages=matches)
    if mode == "refs":
        matches = [r for r in case["references"] if r["declaration"] == function]
        return reply(None if matches else "sem_referencias_observadas", function=functions[function],
                     references=matches)
    raise ValueError(mode)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=DATA)
    p.add_argument("--revision")
    p.add_argument("unit")
    p.add_argument("profile")
    sub = p.add_subparsers(dest="mode", required=True)
    at = sub.add_parser("at")
    at.add_argument("line", type=int)
    at.add_argument("column", type=int, nargs="?")
    at.add_argument("--path")
    for mode in ("function", "refs"):
        sub.add_parser(mode).add_argument("function", type=int)
    method = sub.add_parser("method")
    method.add_argument("class_name")
    method.add_argument("selector")
    a = p.parse_args()
    fields = {"at": ("line", "column", "path"), "function": ("function",), "refs": ("function",),
              "method": ("class_name", "selector")}
    try:
        payload = a.data.read_bytes()
        if a.data.suffix == ".gz":
            payload = gzip.decompress(payload)
        result = query(json.loads(payload), a.unit, a.profile, a.revision, a.mode,
                       *(getattr(a, f) for f in fields[a.mode]))
    except (OSError, EOFError, ValueError, KeyError, TypeError, AttributeError):
        result = dict(status="insuficiente", reason="dados_incompletos_ou_alterados")
    print(json.dumps(result, ensure_ascii=False))
    return 2 if result["reason"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
