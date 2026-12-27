"""Evidence traversal over the current snapshot or explicitly selected history."""
import project
from queries import graph_nodes, local_items, provenance_rows, rule_index
from transport import require
from workspace import contained


def step(phase, evidence=None, *, reason=None, level="static"):
    return dict(phase=phase, state="missing" if evidence is None else level,
                evidence=evidence, **({"reason": reason} if reason else {}))


def chain(item, recipe, build):
    native = item.get("link", {})
    live = native.get("state") in ("atual", "histórico")
    selection = native.get("selection")
    entry = native.get("table_entry", {})
    fresh_build = build if live else None
    obj = fresh_build["payload"]["objects"][0] if fresh_build else None
    pp = item.get("pp")
    source_proof = native.get("object_destination")
    if selection and selection.get("language") == "C":
        source_proof = selection.get("provider_source_proof") or {
            key: selection[key] for key in ("provider_source", "provider_line", "object_sha256")
            if key in selection
        }
    c_generation = None
    if entry:
        c_generation = dict(requested_mode=fresh_build["payload"]["mode"], slot=entry["slot"],
                            c_symbol=entry["c_symbol"], table_line=entry["line"],
                            product=obj.get("c_product"), hbmk2_plan=fresh_build["payload"].get("hbmk2_plan"))
    steps = [
        step("physical_source", item.get("site"), reason=None if item.get("site") else "posição não preservada"),
        step("preprocessing", pp, reason=None if pp else "sem cadeia PP comprovada para este uso"),
        step("expression", item.get("expression")),
        step("semantic_resolution", item.get("semantic")),
        step("pcode_emission", item.get("pcode_emission"),
             reason=None if item.get("pcode_emission") else "emissão sem posição correlacionada"),
        step("pcode_final", item.get("pcode_final"),
             reason=None if item.get("pcode_final") else "sem remapeamento após otimização"),
        step("c_generation", c_generation),
        step("c_compilation", obj["fingerprint"] if obj else None),
        step("object_relocation", entry.get("relocation")),
        step("linker_selection", selection, level="selected",
             reason="build desatualizado" if native.get("state") == "desatualizado" else None),
        step("native_source", source_proof),
        step("loading"),
        step("symbol_registration"),
        step("vm_execution", reason="ausente neste build; observe-runtime cobre as fixtures distribuídas"),
    ]
    first = next((edge["phase"] for edge in steps if edge["state"] == "missing"), None)
    return dict(item, recipe=recipe, first_missing=first, steps=steps)


def path_rows(db, snapshot, ns, args, root, members, gen, native_id, name):
    from copy import copy

    options = copy(args)
    options.action = "definition"
    options.details = True
    if name:
        selected_generations = {member["generation"] for member in members}
        entries = (item for item in project.relation_rows(
            db, snapshot, ns, "uses", name, None, None, True, args.build_context)
                   if item["module"] in selected_generations)
    else:
        entries, _ = local_items(db, snapshot, ns, options, root, members, gen, native_id, name)
    at = args.at
    if at:
        at = (str(contained(root, at[0])), int(at[1]), int(at[2]))
        require(at[1] > 0 and at[2] > 0, "linha e coluna devem ser positivas")
    records = {g: data for g, data in provenance_rows(db, members)}
    recipes = {m["generation"]: m["profile"] for m in members}
    for item in entries:
        if "compiler" not in item:
            continue
        group = records[item["module"]]
        origins = [p["origin"] for p in group.get("pp_calls", ())
                   if p["site"] and item["site"][:3] == [p["site"][key]
                                                       for key in ("file", "line", "column")]]
        emissions = [fact for fact in group.get("call_emissions", ())
                     if item["site"][:3] == [fact["site"][key] for key in ("file", "line", "column")]
                     and item["kind"] == fact["role"]
                     and item["compiler"]["id"] == project.token(ns, item["module"], fact["symbol"])
                     and item["owner"] == project.token(ns, item["module"], f"s{fact['owner']}")]
        origins.extend(fact["origin"] for fact in emissions if fact["origin"])
        item["pp"] = sorted(set(filter(None, origins))) or None
        if args.details and item["pp"]:
            nodes = {identity: node for origin in item["pp"]
                     for identity, node in graph_nodes(group["origin_graph"], origin)}
            rules, expansions = rule_index(group.get("rule_timeline", ()))
            related = {
                identity: dict(expansions[identity], definition=rules.get(expansions[identity]["rule"]))
                for identity in sorted({node.get("expansion") for node in nodes.values()} & expansions.keys())
            }
            for expansion in related.values():
                definition = expansion.get("definition") or {}
                nodes.update(graph_nodes(group["origin_graph"], definition.get("origin")))
            item["pp_origin"] = dict(nodes=nodes, expansions=related)
        if emissions:
            item["pcode_emission"] = [dict(owner=item["owner"], buffer_offset=fact["buffer_offset"],
                                          stage="before_optimizer",
                                          instruction_role="push_call_symbol" if fact["role"] == "call"
                                          else "push_function_reference")
                                     for fact in emissions]
            final = [dict(owner=item["owner"], buffer_offset=fact["final_offset"],
                          opcode="HB_P_PUSHFUNCSYM", stage="after_optimizer",
                          **({"block": fact["final_block"]} if "final_block" in fact else {}))
                     for fact in emissions if fact.get("final_offset") is not None]
            if final:
                item["pcode_final"] = final
        if item.get("target") and item["conclusion"] == "local_compiler" and "destination" not in item:
            target = int(item["target"].rsplit(":s", 1)[1])
            scope = db.execute("SELECT * FROM scope WHERE generation=? AND identity=?",
                               (item["module"], target)).fetchone()
            item["destination"] = project.catalog_row(scope, ns)
        item["expression"] = {"kind": item["kind"], "symbol": item["compiler"]["id"]}
        if item.get("target") or item["state"] == "local_native_entry":
            item["semantic"] = {"state": item["state"], "target": item.get("target")}
        yield chain(item, recipes[item["module"]], args.build_context)
    for generation, data in records.items():
        if not at and not (native_id and native_id.startswith("m")):
            continue
        for row in project.message_rows(db, data, generation, ns, None, args.identity):
            site = row.get("site")
            if at and (not site or tuple(site[key] for key in ("file", "line", "column")) != at):
                continue
            item = dict(row, pp=row.get("origin"), expression={"kind": "message", "selector": row["name"]})
            yield chain(item, recipes[generation], None)
