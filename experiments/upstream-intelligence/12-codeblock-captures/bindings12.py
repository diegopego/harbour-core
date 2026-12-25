"""Relaciona somente recibos de objetos e eventos emitidos pelo compilador."""
from collections import Counter, defaultdict


def link(case):
    native = case["native"]
    index = {key: {row["id"]: row for row in native[key]}
             for key in ("block", "frame", "parameter", "instance", "capture")}
    declarations = {str(row["id"]): {**row, "id": str(row["id"])} for row in case["declarations"]}
    table = defaultdict(list)
    dispositions = defaultdict(list)
    selections = defaultdict(list)
    block_frames = defaultdict(list)
    instances = defaultdict(list)
    for row in native["frame"]:
        block_frames[row["block"]].append(row)
    for row in native["instance"]:
        instances[row["parameter"]].append(row)
    for row in native["table"]:
        table[row["capture"]].append(row)
    for row in native["disposition"]:
        dispositions[row["frame"]].append(row)
    for row in native["resolve"]:
        selections[row["expression"]].append(row)

    def emitted(frame):
        while frame:
            if not any(row["disposition"] == "emit" and row["pass"] == 0
                       for row in dispositions[frame]):
                return False
            frame = index["frame"][frame]["parent"]
        return True

    for parameter in native["parameter"]:
        frames = block_frames[parameter["block"]]
        owners = {row["function"] for row in frames}
        identifier = f'P{parameter["id"]}'
        declarations[identifier] = {
            **parameter, "id": identifier, "category": "BLOCK_PARAMETER",
            "function": next(iter(owners)) if len(owners) == 1 else None,
            "instances": [row["id"] for row in instances[parameter["id"]]],
            "eligible": bool(case["valid"] and parameter["origin"].get("identity") and
                             any(emitted(row["frame"]) for row in instances[parameter["id"]])),
        }

    def target(event):
        frame = index["frame"][event["frame"]]
        if event["errors"] or event["pass"] or not emitted(frame["id"]):
            return None, "passagem_sem_emissao_comprovada"
        if event["scope"] == 1:
            descriptor = index["capture"].get(event["capture"])
            declaration = str(event["local"])
            emitted_entries = table[event["capture"]]
            proof = (descriptor and descriptor["event"] < event["event"] < descriptor["end_event"]
                     and descriptor["frame"] == event["holder"] and
                     descriptor["declaration"] == event["local"] and descriptor["slot"] == event["slot"]
                     and event["selected_function"] == event["function"]
                     and len(emitted_entries) == 1 and emitted(event["holder"])
                     and emitted_entries[0]["frame"] == event["holder"]
                     and emitted_entries[0]["slot"] == event["original_slot"])
            return (declaration, "capture") if proof else (None, "elo_de_captura_incompleto")
        if event["scope"] == 2 and event["instance"] and event["selected_frame"] == frame["id"]:
            instance = index["instance"][event["instance"]]
            parameter = index["parameter"][instance["parameter"]]
            if (instance["frame"] == frame["id"] and parameter["block"] == frame["block"] and
                    instance["slot"] == event["slot"]):
                return f'P{parameter["id"]}', "parameter"
        if event["scope"] in (16, 48) and event["static"] and not event["capture"]:
            return f'S{event["static"]}', "static"
        return None, "objeto_nativo_fora_do_recorte"

    uses = []
    for use in case["uses"]:
        row = {**use, "declaration": str(use["declaration"]) if use["declaration"] is not None else None}
        events = selections[use["id"]]
        if events:
            old_events = [(item["slot"], item["scope"], item["access"]) for item in use["events"]]
            assert all((item["slot"], item["scope"], item["operation"]) in old_events for item in events)
            observed = {(index["frame"][event["frame"]]["block"], event["function"]) for event in events}
            resolved = {target(event) for event in events}
            block, function = next(iter(observed)) if len(observed) == 1 else (None, None)
            identifier, relation = next(iter(resolved)) if len(resolved) == 1 else (None, "eventos_divergentes")
            evidence = [event["event"] for event in events]
            eligible = (identifier and declarations.get(identifier, {}).get("eligible")
                        and use["origin"].get("identity") and block and function)
            if not case["valid"]:
                identifier, relation, eligible = None, "unidade_invalida_ou_sem_paridade", False
            elif identifier and not eligible:
                relation = "declaracao_ou_origem_sem_prova"
            row.update(block=block or None, function=function, selections=evidence,
                       declaration=identifier if eligible else None, relation=relation if eligible else None,
                       reason=None if eligible else relation)
            if not any(not event["pass"] and emitted(event["frame"]) for event in events):
                row.update(access="?", access_gap="passagem_sem_emissao_comprovada")
        uses.append(row)
    return list(declarations.values()), uses


def attach(case):
    case["declarations"], case["uses"] = link(case)
    selections = case["native"]["resolve"]
    identified = Counter(event["expression"] for event in selections if event["expression"])
    case["multiplicity"] = {
        "expressions": len(identified), "resolutions": len(selections),
        "auxiliary_without_expression": sum(not event["expression"] for event in selections),
        "additional_resolutions_of_expression": sum(count - 1 for count in identified.values()),
        "physical_block_expressions": len(case["native"]["block"]),
        "frames": len(case["native"]["frame"]), "descriptors": len(case["native"]["capture"]),
        "dispositions": dict(Counter(row["disposition"] for row in case["native"]["disposition"])),
        "passes": dict(Counter(str(row["pass"]) for row in selections)),
    }
