"""Query the published observations as one JSON object per invocation."""
import argparse
import hashlib
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "results/observations.json"


def integrity(case):
    payload = {key: value for key, value in case.items() if key != "integrity"}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def result(reason=None, **details):
    return {"status": "insuficiente" if reason else "observado", "reason": reason, **details}


def query(data, unit, profile, mode, *values):
    case = next((row for row in data["cases"] if (row["unit"], row["profile"]) == (unit, profile)), None)
    if case is None:
        return result("perfil_ausente", unit=unit, profile=profile)
    context = {key: case[key] for key in ("unit", "profile", "revision")}
    if case.get("integrity") != integrity(case):
        return result("dados_incompletos_ou_evento_removido", **context)
    if not case["valid"]:
        return result("unidade_invalida_ou_sem_paridade", **context, runs=case["runs"])
    if mode == "functions":
        return result(**context, functions=[item for item in case["functions"]
                                            if item["accepted"] and not item["synthetic"]])
    if case["registry_only"]:
        return result("perfil_somente_registro_de_funcoes", **context)
    declarations = case["declarations"]
    uses = case["uses"]
    all_records = [("declaration", item) for item in declarations] + [("use", item) for item in uses]
    coverage = {
        "scope": "ParamList, VarDef LOCAL, Variable e LValue nos caminhos instrumentados",
        "exhaustive": False,
        "uses_without_binding": sum(item["declaration"] is None for item in uses),
        "uses_without_access_classification": sum(item["access"] == "?" for item in uses),
        "records_with_partial_or_unknown_origin": sum(item["origin"]["classification"] in
                                                       ("parcial", "desconhecida") for _, item in all_records),
    }
    context["coverage"] = coverage
    if mode == "declarations":
        identifier, = values
        function = next((row for row in case["functions"] if row["id"] == identifier), None)
        if not function or not function["accepted"] or function["synthetic"]:
            return result("funcao_fora_do_recorte", **context)
        return result(**context, function=function,
                      declarations=[row for row in declarations if row["function"] == identifier])
    if mode == "use":
        sequence, = values
        hits = [row for row in uses if row["sequence"] == sequence]
        if not hits:
            return result("sequencia_sem_uso_observado", **context)
        targets = {row["declaration"] for row in hits}
        if len(targets) != 1:
            return result("sequencia_com_alvos_distintos", **context, uses=hits)
        target, = targets
        if target is None:
            reasons = {row["reason"] for row in hits}
            return result(next(iter(reasons)) if len(reasons) == 1 else "evidencia_insuficiente",
                          **context, uses=hits)
        return result(**context, uses=hits,
                      declaration=next(row for row in declarations if row["id"] == target))
    if mode == "uses":
        identifier, = values
        declaration = next((row for row in declarations if row["id"] == identifier and row["eligible"]), None)
        if declaration is None:
            return result("declaracao_fora_do_recorte", **context)
        return result(**context, declaration=declaration,
                      uses=[row for row in uses if row["declaration"] == identifier])
    if mode == "inverse":
        path, revision, start, end = values
        meta = case["files"].get(path)
        if meta is None:
            return result("arquivo_fora_do_perfil", **context)
        if meta["sha256"] != revision:
            return result("revisao_errada", **context, expected=meta["sha256"])
        if not 0 <= start < end <= meta["bytes"]:
            return result("intervalo_invalido", **context)
        hits = []
        for kind, row in all_records:
            parts = [part for part in row["origin"]["fragments"] if
                     (origin := part["origin"]) and origin["path"] == path
                     and start < origin["range"][1] and origin["range"][0] < end]
            if parts:
                hits.append({"kind": kind, "record": row, "matching_fragments": parts})
        return result(None if hits else "cobertura_incompleta_sem_correspondencia", **context, matches=hits)
    raise ValueError(mode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("unit")
    parser.add_argument("profile")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("functions")
    modes.add_parser("declarations").add_argument("function", type=int)
    modes.add_parser("use").add_argument("sequence", type=int)
    modes.add_parser("uses").add_argument("declaration", type=int)
    inverse = modes.add_parser("inverse")
    inverse.add_argument("path")
    inverse.add_argument("sha256")
    inverse.add_argument("start", type=int)
    inverse.add_argument("end", type=int)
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
