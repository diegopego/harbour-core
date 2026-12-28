"""Snapshot-scoped traversal of compiler and linker evidence."""
from collections import defaultdict, deque
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

import project
from authority import selector
from live import milliseconds
from queries import graph_nodes, provenance_rows


def occurrences(db, snapshot, ns, members, build, public, details):
    physical = defaultdict(dict)
    for row in project.relation_rows(db, snapshot, ns, "uses", None, None, None, True, build):
        physical[row["module"]][tuple(row["site"])] = row

    for generation, data in provenance_rows(db, members):
        sites = physical[generation]
        expanded = defaultdict(list)
        for ordinal, emission in enumerate(data.get("graph_emissions", data.get("call_emissions", ()))):
            emission = dict(emission, id=project.token(ns, generation, f"e{ordinal}"))
            if "pp_ordinal" in emission:
                expanded[emission["pp_ordinal"]].append(emission)
            point = emission["site"]
            if point:
                key = tuple(point[field] for field in ("file", "line", "column", "start", "end"))
                if (key in sites and sites[key]["kind"] == emission["role"]
                        and sites[key]["compiler"]["id"] == project.token(ns, generation, emission["symbol"])
                        and sites[key]["owner"] == project.token(ns, generation, f"s{emission['owner']}")):
                    sites[key].setdefault("emissions", []).append(emission)
        for row in sites.values():
            if details:
                row["origin_nodes"] = {key: node for emission in row.get("emissions", ())
                                       for key, node in graph_nodes(data["origin_graph"], emission["origin"])}
            yield row
        for ordinal, call in enumerate(data.get("pp_calls", ())):
            if call["site"]:
                key = tuple(call["site"][field] for field in ("file", "line", "column", "start", "end"))
                if (key in sites and sites[key]["kind"] == call["kind"]
                        and sites[key]["compiler"]["id"] == project.token(ns, generation, call["symbol"])
                        and sites[key]["owner"] == project.token(ns, generation, f"s{call['owner']}")):
                    continue
            symbol = data["symbols"][str(call["symbol"])]
            target = call["target"]
            external = target is None and not (symbol.get("deferred") or symbol.get("local"))
            candidates = [identity for identity in public[call["name"]]
                          if identity.split(":")[1] != str(generation)] if external else []
            state = ("local_compiler" if target is not None else
                     "runtime_dependent" if symbol.get("deferred") else
                     "local_native_entry" if symbol.get("local") else
                     "external_candidate" if len(candidates) == 1 else
                     "external_ambiguous" if candidates else "external_unresolved")
            yield dict(id=project.token(ns, generation, f"pp{ordinal}"), module=generation,
                       owner=project.token(ns, generation, f"s{call['owner']}"),
                       target=project.token(ns, generation, f"s{target}") if target is not None else None,
                       name=call["name"], kind=call["kind"], state=state, candidates=candidates,
                       site=None, preprocessing=call,
                       emissions=expanded[ordinal],
                       **({"origin_nodes": dict(graph_nodes(data["origin_graph"], call["origin"]))}
                          if details else {}),
                       compiler=dict(id=project.token(ns, generation, call["symbol"]), **symbol))

        for ordinal, event in enumerate(data.get("messages", ())):
            yield dict(event, id=project.token(ns, generation, f"m{ordinal}"), module=generation,
                       owner=project.token(ns, generation, f"s{event['owner']}"),
                       kind="message_send", state="unresolved_dynamic", candidates=[])


def destination(ns, row, nodes):
    selected = row.get("link", {}).get("selection")
    if selected:
        generation = selected.get("provider_generation")
        scope = selected.get("provider_scope")
        identity = project.token(ns, generation, f"s{scope}")
        return (identity if identity in nodes else None), "build_selected"
    target = row.get("target")
    return target, "direct" if target else row["state"]


def traverse(adjacency, start, depth, budget):
    queue = deque([(start, ())])
    visited = {start}
    rows = []
    processed = 0
    depth_limited = False
    while queue:
        node, path = queue.popleft()
        edges = adjacency.get(node, ())
        if len(path) == depth:
            depth_limited |= bool(edges)
            continue
        for edge in edges:
            if processed == budget:
                return rows, processed, "edge_budget"
            processed += 1
            neighbor, relationship = edge
            trail = (*path, relationship["id"])
            rows.append(dict(relationship, depth=len(trail), path=trail))
            if neighbor and neighbor not in visited and relationship["state"] in ("direct", "build_selected"):
                visited.add(neighbor)
                queue.append((neighbor, trail))
    return rows, processed, "depth" if depth_limited else None


def graph_query(db, snapshot, ns, args, unit, members, answer):
    started = perf_counter()
    nodes = {node["id"]: node for row in db.execute(
        "SELECT s.*,m.unit,m.profile AS recipe " + project.CATALOG + " ORDER BY m.unit,s.identity",
        (snapshot,)) for node in [dict(project.catalog_row(row, ns), unit=row["unit"], recipe=row["recipe"])]}
    roots = [node for node in nodes.values() if
             (args.identity == node["id"] if args.identity else selector(args.name) == node["name"])
             and (not unit or unit == node["unit"]) and (not args.recipe or args.recipe == node["recipe"])]
    if len(roots) != 1:
        return dict(answer, state="ambiguous_symbol" if roots else "unknown_symbol",
                    candidates=roots[:100], candidates_observed=len(roots))

    order = defaultdict(dict)
    scopes = db.execute("SELECT s.* FROM project_member m JOIN scope s ON s.generation=m.generation "
                        "WHERE m.snapshot=? AND s.parent IS NOT NULL ORDER BY m.unit,s.identity",
                        (snapshot,)).fetchall()
    scope_owners = {project.token(ns, row["generation"], f"s{row['identity']}"):
                    project.token(ns, row["generation"], f"s{row['parent']}") for row in scopes}

    def enclosing_routine(owner):
        while owner not in nodes and owner in scope_owners:
            owner = scope_owners[owner]
        return owner

    blocks = [dict(project.catalog_row(row, ns), operation="codeblock_creation",
                   parent=project.token(ns, row["generation"], f"s{row['parent']}"))
              for row in scopes if row["category"] == "BLOCK" and enclosing_routine(
                  project.token(ns, row["generation"], f"s{row['parent']}")) == roots[0]["id"]]
    public = defaultdict(list)
    for node in nodes.values():
        if node["visibility"] == "public":
            public[node["name"]].append(node["id"])
    for occurrence in occurrences(db, snapshot, ns, members, args.build_context, public, args.details):
        owner = occurrence["owner"]
        caller = enclosing_routine(owner)
        if caller not in nodes:
            continue
        target, state = destination(ns, occurrence, nodes)
        if occurrence["kind"] == "function_ref":
            state = "reference_only"
        # Calls inside a block establish a lexical dependency. Evaluation of
        # the block is a separate operation and is not inferred here.
        relationship = (caller, target, state, occurrence["kind"], owner != caller,
                        tuple(occurrence["candidates"]), occurrence["name"])
        order[relationship][occurrence["id"]] = occurrence

    adjacency = defaultdict(list)
    reverse = args.direction in ("callers", "impact")
    for (caller, target, state, kind, nested, candidates, name), sites in order.items():
        first = next(iter(sites))
        edge = dict(id=first, caller=caller, destination=target, candidates=candidates,
                    name=name, state=state, kind=kind, nested_scope=nested,
                    site_count=len(sites), occurrences=list(sites.values()) if args.details else list(sites))
        if reverse:
            if target:
                adjacency[target].append((caller, edge))
            for candidate in candidates:
                if candidate != target:
                    adjacency[candidate].append((caller, dict(edge, state="candidate",
                                                              resolution=state, matched_candidate=candidate)))
        else:
            adjacency[caller].append((target, edge))
    graph_ms = milliseconds(started)
    traversal = perf_counter()
    rows, processed, truncated = traverse(adjacency, roots[0]["id"], args.depth, args.edge_budget)
    traversal_ms = milliseconds(traversal)
    end = args.offset + args.limit
    page = rows[args.offset:end]
    endpoints = {identity for row in page for identity in
                 (row["caller"], row["destination"], *row["candidates"]) if identity in nodes}
    return dict(answer, root=roots[0], rows=page, returned=len(page), observed=len(rows),
                nodes={identity: nodes[identity] for identity in sorted(endpoints)},
                block_creations=blocks[:100] if args.details else [],
                block_creations_observed=len(blocks),
                next_offset=end if end < len(rows) else None,
                truncated=truncated, edges_examined=processed, graph_ms=graph_ms,
                traversal_ms=traversal_ms, process_peak_rss_kib=getrusage(RUSAGE_SELF).ru_maxrss,
                execution="not_established",
                graph_scope="compiler_occurrences_and_explicit_build",
                evidence_limits=dict(runtime_observation="not_joined", callback_dispatch="unresolved",
                                     argument_flow="unsupported"),
                limits=dict(depth=args.depth, edge_budget=args.edge_budget))
