"""Cruze relações observadas em objetos e posições do compilador."""
from collections import Counter, defaultdict

from evidence import evidence as call_evidence, index, only


def roots(origin):
    return {part["root"] for part in origin["fragments"] if part["root"] and part["origin"]}


def physical(origin, path):
    return [part["origin"] for part in origin["fragments"]
            if part["origin"] and part["origin"]["path"] == path]


def project(case, rows, call_rows, position):
    uses = call_evidence(case, call_rows, position)
    uses_by_expression = {row["expression"]: row for row in uses}
    calls_initial = {row["id"]: row for row in uses}
    symbols = {row["id"]: row for row in rows["symbol"]}
    functions = {row["id"]: dict(id=row["id"], name=row["registered_name"], scope=row["function_scope"],
                                origin=position(row["origin"]["sequence"]))
                 for row in case["functions"] if row["accepted"] and not row["synthetic"]}
    sites = index(rows["site"], "expression")
    sends = index(rows["send"], "expression")
    receivers = index(rows["receiver"], "expression")
    selections = index(rows["selection"], "expression")
    operations = index(rows["operation"], "expression")
    arguments = index(rows["argument"], "operation")
    results = index(rows["call-result"], "expression")
    expr_types = {row["id"]: row["type"] for row in rows["expression"]}
    frames = {row["id"]: row for row in case["native"]["frame"]}
    dispositions = index(case["native"]["disposition"], "frame")
    variables = {row["id"]: row for row in case["uses"]}
    copies = {row["target"]: row for row in rows["copy"]}

    def lineage(expression):
        ids = [expression]
        edges = []
        while expression in copies:
            edge = copies[expression]
            expression = edge["source"]
            assert expression not in ids
            ids.append(expression)
            edges.append(edge)
        return ids, edges

    def original(table, ids):
        return only([row for identity in ids for row in table[identity]])

    def variable(binding):
        row = variables.get(binding)
        if row and row["declaration"]:
            return dict(expression=binding, declaration=row["declaration"], access=row["access"],
                        events=row["events"])
        return None

    def frame_emitted(frame_id):
        seen = set()
        while frame_id:
            frame = frames.get(frame_id)
            if (frame_id in seen or not frame or not frame["block"] or frame["pass"] or
                    [x["disposition"] for x in dispositions[frame_id]] != ["emit"]):
                return False
            seen.add(frame_id)
            frame_id = frame["parent"]
        return True

    messages = []
    for expression in sorted(sends.keys() | operations.keys()):
        ids, copies_used = lineage(expression)
        syntax = original(sends, ids)
        receiver = original(receivers, ids)
        call_result = original(results, ids)
        origin = position(syntax["sequence"] if syntax else 0)
        normalized = syntax["normalized"] if syntax and syntax["normalized"] != "-" else None
        form = syntax["source"] if syntax else "origem_sintatica_nao_observada"
        call_origin = calls_initial[call_result["call"]]["origin"] if call_result else None
        owner = syntax["owner"] if syntax else None
        record = dict(expression=expression, syntax=syntax, origin=origin, normalized=normalized,
                      source=form, constructor_call=call_origin, owner=owner, copies=copies_used,
                      physical_spelling=[part["value"] for part in origin["fragments"] if part["origin"]],
                      operations=[], dynamic_target=None)
        messages.append(record)
        for op in operations[expression]:
            candidates = [row for row in selections[expression]
                          if row["frame"] == op["frame"] and row["event"] < op["event"]
                          and bool(row["setter"]) == op["role"].startswith("atribuicao")]
            selection = only(candidates)
            observed = selection and selection["receiver"]
            source_ids, receiver_copies = lineage(observed) if observed else ([], [])
            source_receiver = receiver if receiver and receiver["receiver"] in source_ids else None
            span = [source_receiver["first"], source_receiver["last"]] if source_receiver else None
            position_first = position(span[0]) if span and span[0] == span[1] else None
            var = variable(selection["binding"]) if selection else None
            reference_receiver = uses_by_expression.get(selection["receiver_call"]) if selection else None
            if reference_receiver and reference_receiver["kind"] == "referencia":
                receiver_kind, position_first = "referencia_funcao", reference_receiver["origin"]
            elif position_first and position_first.get("pp_hex") == "3a":
                receiver_kind = "self_abreviado"
            elif not observed:
                receiver_kind = "with_object" if selection else "selecao_indeterminada"
            else:
                receiver_kind = "expressao"
            frame = frames.get(op["frame"], {})
            args = []
            for arg in arguments[op["id"]]:
                arg_ids, _ = lineage(arg["expression"])
                arg_site = original(sites, arg_ids)
                arg_origin = position(arg_site["first"]) if arg_site and arg_site["first"] == arg_site["last"] else None
                args.append(dict(arg, origin=arg_origin))
            record["operations"].append(dict(op, selection=selection,
                confirmed=bool(case["valid"] and selection and frame_emitted(op["frame"])),
                symbol=symbols.get(selection["symbol"]) if selection else None, block=frame.get("block"),
                receiver=dict(expression=observed or None, type=expr_types.get(observed), kind=receiver_kind,
                              pp_span=span, origin=position_first, syntax=source_receiver, copies=receiver_copies,
                              binding=var, reference=reference_receiver if receiver_kind=="referencia_funcao" else None),
                arguments=args))

    candidates = defaultdict(list)
    for row in messages:
        for op in row["operations"]:
            if (op["confirmed"] and op["role"] == "invocacao" and op["symbol"]
                    and physical(row["origin"], "include/hbclass.ch")):
                candidates[op["symbol"]["name"]].append((row, op))
    classes, installations = [], []
    for row, op in candidates["NEW"]:
        first = only([a for a in op["arguments"] if a["index"] == 1 and not a["element"]])
        assignment = only([a for a in rows["assignment"] if a["value"] == row["expression"]
                           and a["owner"] == row["owner"] and a["event"] < op["event"]])
        binding = variable(assignment["binding"]) if assignment else None
        owner = functions.get(row["owner"])
        if (first and first["origin"] and binding and owner and
                roots(first["origin"]) & roots(owner["origin"])):
            classes.append(dict(owner=owner["id"], name=bytes.fromhex(first["value"]).decode("ascii"),
                                origin=first["origin"], operation=op["id"], assignment=assignment,
                                binding=binding, expression=row["expression"]))
    for row, op in candidates["ADDMETHOD"]:
        first = only([a for a in op["arguments"] if a["index"] == 1 and not a["element"]])
        second = only([a for a in op["arguments"] if a["index"] == 2 and not a["element"]])
        ref = uses_by_expression.get(second["call"]) if second else None
        binding = op["receiver"]["binding"]
        cls = only([cls for cls in classes if binding and cls["owner"] == row["owner"]
                    and cls["binding"]["declaration"] == binding["declaration"]])
        implementation = functions.get(ref["declaration"]) if ref and ref["kind"] == "referencia" else None
        proven = bool(cls and first and first["origin"] and implementation and implementation["scope"] & 2
                      and roots(first["origin"]) & roots(ref["origin"]) & roots(implementation["origin"])
                      and roots(cls["origin"]) & roots(ref["origin"]) & roots(implementation["origin"]))
        installations.append(dict(operation=op["id"], expression=row["expression"], selector_argument=first,
                                  reference_argument=second, reference=ref, receiver_binding=binding,
                                  class_owner=cls["owner"] if cls else None,
                                  method=bytes.fromhex(first["value"]).decode("ascii") if first and first["value"] else None,
                                  implementation=implementation["id"] if proven else None,
                                  state="codigo_de_instalacao_emitido" if proven else "cadeia_insuficiente"))
    data_members = []
    for row, op in candidates["ADDMULTIDATA"]:
        binding = op["receiver"]["binding"]
        cls = only([cls for cls in classes if binding and cls["owner"] == row["owner"]
                    and cls["binding"]["declaration"] == binding["declaration"]])
        for arg in op["arguments"]:
            if cls and arg["index"] == 4 and arg["element"] and arg["origin"] and arg["origin"]["stringified"]:
                data_members.append(dict(class_owner=cls["owner"], operation=op["id"], argument=arg))
    lexical = defaultdict(set)
    for installation in installations:
        if installation["implementation"]:
            lexical[installation["implementation"]].add(installation["class_owner"])
    for row in messages:
        owners = lexical.get(row["owner"], set())
        row["lexical_class"] = next(iter(owners)) if len(owners) == 1 else None

    count = dict(physical_occurrences=sum(bool(row["physical_spelling"]) and bool(row["syntax"]) for row in messages),
                 expressions=len(messages), data_members=len(data_members), receiver_expressions=len({op["receiver"]["expression"] for row in messages
                                                                       for op in row["operations"]
                                                                       if op["receiver"]["expression"]}),
                 symbols=len(symbols), operations=len(rows["operation"]),
                 operations_confirmed=sum(op["confirmed"] for row in messages for op in row["operations"]),
                 method_references=sum(bool(row["reference"] and row["reference"]["kind"] == "referencia")
                                       for row in installations),
                 installations_observed=len(installations),
                 installations_proven=sum(bool(row["implementation"]) for row in installations),
                 gaps=dict(Counter(row["source"] for row in messages if not row["physical_spelling"])),
                 receiver_without_physical_origin=sum(not (op["receiver"]["origin"] or {}).get("fragments")
                                                      for row in messages for op in row["operations"]))
    return dict(messages=messages, classes=classes, installations=installations, data_members=data_members,
                functions=list(functions.values()), references=[u for u in uses if u["kind"] == "referencia"],
                direct_calls=[u for u in uses if u["kind"] in ("expressao", "comando")],
                counts=count)
