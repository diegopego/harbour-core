"""Structural sends and function references. No receiver or dispatch inference."""
import json

import project
from build import OBSERVER_ABI
from live import digest, relation_digest
from transport import require
from workspace import contained


def lineage(graph, matches, *roots):
    """Keep matched inputs distinct from direct PP ancestors."""
    result, pending = {}, list(roots)
    while pending:
        key = pending.pop()
        if key and key not in result:
            node = graph[str(key)]
            result[key] = node
            pending.extend(node.get("inputs", ()))
            if "expansion" in node:
                pending.extend(matches.get(str(node["expansion"]), ()))
    return result


def rows(data, member, namespace, at, identity, details):
    gen, unit, recipe = (member[k] for k in ("generation", "unit", "profile"))
    collection = data["collection"]
    run = collection["run"]
    nodes, graph, rel = data["expression_origins"], data["origin_graph"], data["relations"]
    require(data["expression_session"] == run and collection["profile"] == recipe and
            collection["ticket"] == gen and data["transport"] == OBSERVER_ABI and
            digest([run, recipe, nodes]) == data["expression_digest"] and
            relation_digest(data, gen, recipe, unit) == data["relation_digest"],
            "relações, produto ou geração adulterados")

    def local(key):
        return project.token(namespace, gen, key)

    def node(key):
        if key:
            expr = nodes[str(key)]
            return dict(id=local(f"e{key}"), expanded=expr["expanded"], origin=expr["origin"],
                        site=expr["site"], decision=expr["decision"], bindings=expr["bindings"])

    def sources(*origins):
        return lineage(graph, rel["matches"], *origins)

    def physical(trace):
        return [dict(v, origin=k) for k, v in trace.items() if v["kind"] == "physical"]

    def hit(trace):
        return any(p["file"] == at[0] and p["line"] == at[1] and
                   0 <= at[2] - p["column"] < p["interval"][1] - p["interval"][0]
                   for p in physical(trace))

    def scope(key):
        if key:
            origin = rel["routine_origins"].get(str(key))
            return dict(rel["scopes"][str(key)], id=local(f"s{key}"), origin=origin,
                        sources=physical(sources(origin)), direct_sources=physical(lineage(graph, {}, origin)))

    def argument(arg):
        child = arg["child"]
        literal = arg["literal_hex"]
        item = dict(arg, expression=node(child), literal=None if literal is None else
                    bytes.fromhex(literal).decode(errors="backslashreplace"))
        if arg["role"] != "function_ref":
            return item
        expr = nodes[str(child)] if child else None
        selections = expr["selections"] if expr else []
        selection = selections[0] if len(selections) == 1 and selections[0]["role"] == "F" else None
        symbol = data["symbols"][str(selection["symbol"])] if selection else None
        target = symbol.get("target") if symbol else None
        provider = scope(target) if target and symbol.get("local") and not symbol.get("deferred") and symbol.get("table_owner") == target else None
        return dict(item, selection=selection, symbol=symbol, provider=provider,
                    first_missing="reference-expression" if not expr else "reference-selection" if not selection
                    else "local-provider" if not provider else "runtime-installation")

    common = dict(unit=unit, recipe=recipe, generation=gen, collection=run, transport=data["transport"],
                  products=collection["products"], runtime_session=None, installation=None, dispatch=None,
                  receiver_class=None, product_selection=None)
    if details:
        common["invocation"] = collection["argv"]
    for key, send in rel["sends"].items():
        # Expression IDs also address the same nodes in expression-origin.
        if identity and identity != "e" + key:
            continue
        parent = nodes[key]
        children = [a["child"] for a in send["arguments"] if a["child"]]
        trace = sources(parent["origin"], *(nodes[str(c)]["origin"] for c in children))
        if at and not hit(trace):
            continue
        arguments = [argument(a) for a in send["arguments"]]
        refs = [a for a in arguments if a["role"] == "function_ref"]
        result = dict(common, kind="send", id=local("e" + key), selector=parent["expanded"],
                      owner=scope(parent["owner_id"]), receiver=node(send["receiver"]),
                      expression=node(key), arguments=arguments, sources=physical(trace),
                      first_missing="receiver-class" if refs else "direct-function-reference")
        if details:
            result.update(origins=trace, matched_inputs={n["expansion"]: rel["matches"].get(str(n["expansion"]), [])
                                                        for n in trace.values() if "expansion" in n})
        yield result
    for decl in rel["members"]:
        key = "m" + str(decl["token"])
        if identity and identity != key:
            continue
        trace = sources(decl["origin"])
        if not at or hit(trace):
            yield dict(common, **decl, id=local(key), kind="declaration", sources=physical(trace),
                       first_missing="registration-link")


def query(db, root, namespace, members, args, native_id, answer):
    at = None
    if args.at:
        path, line, column = args.at
        at = str(contained(root, path)), int(line), int(column)
        require(min(at[1:]) > 0, "posição inválida")
    else:
        require(native_id and native_id[0] in "em" and native_id[1:].isdigit(), "ID de envio ou declaração exigido")
    hits = []
    try:
        for member in members:
            raw, = db.execute("SELECT provenance FROM generation WHERE id=?", (member["generation"],)).fetchone()
            hits.extend(rows(json.loads(raw), member, namespace, at, native_id, args.details))
    except (TypeError, AttributeError, IndexError, KeyError) as exc:
        raise ValueError("evidência estrutural incompleta") from exc
    counts = {kind: sum(row["kind"] == kind for row in hits) for kind in ("send", "declaration")}
    return dict(answer, rows=hits, observed=len(hits), counts=counts,
                resolution="ambiguous" if max(counts.values()) > 1 else "observed" if hits else "unknown",
                first_missing=None if hits else "physical-send-or-declaration")
