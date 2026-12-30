"""Join native handles inside a single generation. Never evaluate an expression."""
import guard
import project
from live import relation_digest
from transport import require


def describe(db, namespace, snapshot, item, data, key):
    generation = item["generation"]
    require(data["relation_digest"] == relation_digest(data, generation, item["recipe"], item["unit"]),
            "relações, produto ou geração adulterados")
    graph = data["relations"]
    nodes = data["expression_origins"]
    edges = graph["edges"]

    def opaque(local):
        return project.token(namespace, generation, local)

    def declaration(local):
        row = graph["declarations"].get(str(local))
        if row:
            return dict(row, id=opaque(local), scope=opaque("s" + str(row["owner_id"])))

    def node(local):
        row = nodes[str(local)]
        return dict(id=opaque("e" + str(local)), site=row["site"], expanded=row["expanded"],
                    owner=opaque("s" + str(row["owner_id"])), origin=row["origin"],
                    decision=row["decision"], type_code=row["steps"][0]["type"],
                    bindings=[dict(b, declaration=declaration(b["target"])) for b in row["bindings"]])

    def children(parent, roles):
        return [dict(role=e["role"], expression=node(e["child"])) for e in edges
                if e["parent"] == parent and e["role"] in roles]

    if any(step["phase"] == "function-ref" for step in item["steps"]):
        return dict(kind="function-reference", arguments=[], consumers=[], returns=[], provider=None,
                    first_missing="no-invocation", product_selection=None, data_dependence=None,
                    runtime_value=None, static_value=None, emissions=[], inputs=[], candidates=[])

    candidates = []
    selected = [s for s in item["selections"] if s["role"] == "C"]
    symbol = data["symbols"][str(selected[0]["symbol"])] if len(selected) == 1 else {}
    target = symbol.get("target")
    provider = graph["scopes"].get(str(target))
    if provider:
        provider = dict(provider, id=opaque("s" + str(target)), evidence="compiler-symbol-target")
    elif symbol and item["site"]:
        # Reuse the catalog's candidate policy. No cross-unit handle joins.
        for row in project.relation_rows(db, snapshot, namespace, "outgoing", name=None, unit=item["unit"],
                                         identity=None, details=True, build_context=None, recipe=item["recipe"]):
            if (row["module"] == generation and row["compiler"]["id"] == opaque(selected[0]["symbol"])
                    and row["site"] == [item["site"][k] for k in ("file", "line", "column", "start", "end")]):
                candidates.extend(row.get("candidates", []))
    returns = [dict(keyword=r["site"], origin=r["origin"], expression=node(r["child"]),
                    operands=children(r["child"], ("left", "right")), evidence="parser-return",
                    first_missing="executed-return")
               for r in graph["returns"] if r["owner"] == target]
    consumers = []
    for e in edges:
        if e["child"] == key and e["role"] in guard.CHILD:
            consumers.append(dict(role=e["role"], position=e["position"], expression=node(e["parent"]),
                                  receivers=children(e["parent"], ("receiver",)),
                                  evidence="frontend-child", first_missing="data-dependence"))
    for r in graph["returns"]:
        if r["child"] == key:
            consumers.append(dict(role="return", keyword=r["site"], evidence="parser-return",
                                  first_missing="executed-return"))

    # Independent projection of native edges, without reconstructing the parent.
    links = [dict(role=e["role"], position=e["position"], parent=opaque("e" + str(e["parent"])))
             for e in edges if e["child"] == key and e["role"] in guard.CHILD]
    emissions = graph["dispatch"].get(str(key), [])
    emission = emissions[0] if len(emissions) == 1 else {}
    frame = graph["frames"].get(str(target), {})
    formals = graph["formals"].get(str(target), {})
    actuals = emission.get("arguments", [])
    inputs = graph["inputs"].get(str(key), [])
    parsed = [e for e in edges if e["parent"] == key and e["role"] == "argument"]
    pushed = [e for e in edges if e["parent"] == key and e["role"] == "push"]
    # Restrict the proof to the ordinary fixed frame. No rule for gaps,
    # expansion, excess, macros, references or transformed nodes.
    fixed = (provider and provider.get("visibility") == "static" and symbol.get("local")
             and symbol.get("table_owner") == target and not symbol.get("deferred") and frame.get("positional_locals") and not frame["variadic"]
             and emission and not emission["macro"] and emission["count"] == frame["formals"]
             == len(inputs) == len(actuals) == len(parsed) == len(pushed)
             and all(a["role"] == "expression" for a in actuals + inputs))
    arguments = []
    for edge in parsed:
        pos, child = edge["position"], edge["child"]
        witness = dict(edge, role="push")
        same = (pushed.count(witness) == 1 and
                any(a["ordinal"] == pos and a["token"] == nodes[str(child)]["token"] for a in actuals))
        formal = declaration(formals[str(pos)]) if fixed and same and str(pos) in formals else None
        arguments.append(dict(position=pos, expression=node(child), token=nodes[str(child)]["token"], formal=formal,
                              evidence="parser-argument", push_confirmed=same,
                              association="native-push/local-parameter" if formal else None,
                              first_missing="data-dependence" if formal else
                              "provider-selection" if not target else "fixed-parameter-witness"))
    # This is an inverse binding index, not a reaching-definitions analysis.
    related = {a["formal"]["identity"] for a in arguments if a["formal"]}
    for consumer in consumers:
        for receiver in consumer.get("receivers", []):
            related.update(b["target"] for b in receiver["expression"]["bindings"])
    uses = [dict(expression=node(int(k)), evidence="same-declaration",
                 parents=[dict(role=e["role"], expression=node(e["parent"])) for e in edges
                          if e["child"] == int(k) and e["role"] != "push"])
            for k, row in nodes.items() if any(b["target"] in related for b in row["bindings"])]
    for consumer in consumers:
        if consumer["role"] == "assigned" and len(consumer["receivers"]) != 1:
            consumer["first_missing"] = "receiver-expression"
    receiver_gap = any(c["first_missing"] == "receiver-expression" for c in consumers)
    missing_arguments = not (emission.get("count") == 0 or (parsed and len(parsed) == len(inputs)))
    push_gap = missing_arguments or any(not a["push_confirmed"] for a in arguments)
    formal_gap = missing_arguments or any(not a["formal"] for a in arguments)
    return dict(kind="call", result_use=emission.get("use"), same_declaration_uses=uses, inputs=inputs, provider=provider,
                consumer_links=links,
                parameter_slots=[formals.get(str(i)) for i in range(1, len(inputs) + 1)] if fixed else [],
                candidates=candidates, arguments=arguments, returns=returns,
                consumers=consumers, emissions=emissions, product_selection=None, data_dependence=None,
                static_value=None, runtime_value=None,
                first_missing=dict(destination=None if target else "provider-selection" if symbol else item["first_missing"],
                                   arguments="argument-expression" if missing_arguments else None,
                                   push="argument-push" if push_gap else None,
                                   formal="formal-association" if formal_gap else None,
                                   receiver="receiver-expression" if receiver_gap else None,
                                   execution="not-observed",
                                   returns=None if returns else "explicit-return" if target else "provider-selection",
                                   consumer=None if consumers or emission.get("use") == "discard" else "consumer-expression",
                                   value="data-dependence"))
