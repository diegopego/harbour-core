"""Relacione somente identidades entregues pelo compilador."""
from collections import Counter, defaultdict


def index(rows, key):
    buckets = defaultdict(list)
    for row in rows:
        buckets[row[key]].append(row)
    return buckets


def only(rows):
    return rows[0] if len(rows) == 1 else None


DIRECT = {
    "HB_P_FUNCTION": "expressao", "HB_P_FUNCTIONSHORT": "expressao",
    "HB_P_DO": "comando", "HB_P_DOSHORT": "comando",
}
MACRO = {"HB_P_MACRODO", "HB_P_MACROFUNC"}


def evidence(case, trace, position):
    refs = index(trace["reference"], "previous")
    reductions = index(trace["reduced"], "expression")
    closes = index(trace["end-expression"], "expression")
    selections = index(trace["select"], "expression")
    operations = index(trace["operation"], "expression")
    associations = index(trace["association"], "symbol")
    final = index(trace["final"], "symbol")
    declarations = {f["id"]: f for f in case["functions"] if f["accepted"] and not f["synthetic"]}
    frames = {f["id"]: f for f in case["native"]["frame"]}
    dispositions = index(case["native"]["disposition"], "frame")
    symbols = {s["symbol"]: s for s in trace["symbol"]}
    sequence_counts = Counter(s["sequence"] for s in trace["syntax"])
    uses = []

    def emitted(frame):
        while frame:
            stages = dispositions[frame["id"]]
            if (not frame["block"] or frame["pass"] or
                    [stage["disposition"] for stage in stages] != ["emit"]):
                return False
            parent = frame["parent"]
            frame = frames.get(parent)
            if parent and frame is None:
                return False
        return True

    for syntax in trace["syntax"]:
        initial = syntax["expression"]
        reference = only(refs[initial])
        expression = reference["expression"] if reference else initial
        origin = position(syntax["sequence"])
        use = dict(id=initial, expression=expression, syntax=syntax["event"], origin=origin,
                   owner=syntax["owner"] or None, block=None, kind="sintaxe",
                   declaration=None, name_transformed=None)
        uses.append(use)
        selected_rows, op_rows = selections[expression], operations[expression]
        use.update(selections=[s["event"] for s in selected_rows], operations=[o["event"] for o in op_rows])
        if reference:
            use["conversion"] = reference["event"]
        select, operation = only(selected_rows), only(op_rows)
        frame = frames.get(select["frame"]) if select else frames.get(syntax["frame"])
        if frame:
            use.update(block=frame["block"] or None, frame=frame["id"])
        if not case["valid"]:
            use["state"] = "unidade_invalida_ou_sem_paridade"
            continue
        if not origin.get("lexer_name") or sequence_counts[syntax["sequence"]] != 1:
            use["state"] = "identidade_lexica_insuficiente"
            continue
        close = only(closes[expression])
        beginning = reference["event"] if reference else syntax["event"]
        intermediate = only(closes[initial])
        if (not close or close["event"] <= beginning or len(refs[initial]) > 1 or
                reference and (not intermediate or not syntax["event"] < beginning < intermediate["event"]
                               or selections[initial] or operations[initial]) or
                any(not beginning < row["event"] < close["event"] for row in selected_rows + op_rows)):
            use["state"] = "cadeia_de_expressoes_incompleta"
            continue
        if not selected_rows and not op_rows:
            reduced = only(reductions[expression])
            if reduced and beginning < reduced["event"] < close["event"]:
                use.update(state="expressao_reduzida", reduction=reduced["event"])
            else:
                use["state"] = ("objeto_reescrito_na_construcao" if not syntax["initial_call"]
                                else "sem_emissao_observada")
            continue
        if not selected_rows:
            use["state"] = ("operacao_nativa_sem_chamada" if operation and operation["operation"] not in (DIRECT.keys() | MACRO)
                            else "selecao_ausente")
            continue
        if (not select or select["sequence"] != syntax["sequence"] or select["owner"] != syntax["owner"]
                or (select["frame"] and not frame)):
            use["state"] = "selecao_ambigua_ou_proprietario_desconhecido"
            continue
        if not emitted(frame):
            use["state"] = "quadro_sem_emissao_confirmada"
            continue
        if (reference and select["path"] == "ref" and operation and
                operation["operation"] in ("HB_P_PUSHSYM", "HB_P_PUSHSYMNEAR") and
                select["event"] < operation["event"] and select["frame"] == operation["frame"]):
            use["kind"] = "referencia"
        elif (not reference and select["path"] == "call" and operation and
              select["event"] < operation["event"] and select["frame"] == operation["frame"]):
            use["kind"] = DIRECT.get(operation["operation"], "fora_do_recorte")
        else:
            use["state"] = "emissao_sem_classificacao_confirmada"
            continue
        symbol = symbols[select["symbol"]]
        use.update(symbol=symbol["symbol"], name=symbol["name"],
                   name_transformed=origin["lexer_name"] != symbol["name"])
        closing = only(final[symbol["symbol"]])
        if not closing or closing["event"] <= select["event"]:
            use["state"] = "estado_final_ausente"
            continue
        use["final"] = closing["event"]
        if use["kind"] == "fora_do_recorte":
            use["state"] = "operacao_fora_do_recorte"
            continue
        if not closing["has_function"]:
            use["state"] = "sem_definicao_local_comprovada"
            continue
        declaration = declarations.get(closing["function"])
        assoc = only(associations[symbol["symbol"]])
        if (not assoc or assoc["site"] != "register" or not declaration or
                assoc["attempt"] != closing["function"] or not assoc["event"] < closing["event"] or
                not symbol["event"] < assoc["event"] or
                (select["has_function"], select["at_emission"]) !=
                ((1, declaration["id"]) if assoc["event"] < select["event"] else (0, 0))):
            use["state"] = "associacao_local_sem_cadeia_completa"
            continue
        use.update(state="declaracao_local_comprovada", declaration=declaration["id"],
                   association=assoc["event"])
    return uses


def totals(trace, uses):
    return {
        "occurrences": len(trace["syntax"]),
        "expressions": len(trace["syntax"]) + len(trace["reference"]),
        "symbols": len(trace["symbol"]),
        "symbols_selected": len({row["symbol"] for row in trace["select"]}),
        "emission_events": len(trace["select"]) + len(trace["operation"]),
        "selections": len(trace["select"]), "operations": len(trace["operation"]),
        "direct_calls": sum(row["kind"] in ("expressao", "comando") for row in uses),
        "references": sum(row["kind"] == "referencia" for row in uses),
        "uses_with_declaration": sum(row["declaration"] is not None for row in uses),
        "definitions_associated": len({row["declaration"] for row in uses if row["declaration"] is not None}),
        "states": dict(Counter(row["state"] for row in uses)),
    }
