"""Value dependencies over final instructions, scoped to an entry and its calls."""
from collections import defaultdict, deque
import json
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

import project
from live import digest, milliseconds


def summarize(frame, *, weak_formals=False):
    """Join finite sets of definitions at each instruction and stack position."""
    code = {row[0]: row for row in frame["instructions"]}
    nodes, edges, calls, returns, gaps = {}, set(), {}, set(), set()
    states, queue = {}, deque()

    def node(key, kind, **facts):
        nodes[key] = dict(kind=kind, **facts)
        return key

    def link(origins, target, kind="data"):
        edges.update((origin, target, kind) for origin in origins)

    def gap(offset, reason):
        key = node(f"gap.{offset}.{reason}", "gap", offset=offset, first_missing=reason)
        gaps.add(key)
        return key

    def enqueue(offset, stack, locals_, result):
        if offset not in code:
            gap(offset, "instruction_boundary")
            return
        old = states.get(offset)
        if old is not None:
            previous, definitions, old_result = old
            result = result | old_result
            if len(previous) != len(stack):
                gap(offset, "stack_shape")
                return
            stack = tuple(left | right for left, right in zip(previous, stack))
            locals_ = {slot: definitions.get(slot, frozenset()) | locals_.get(slot, frozenset())
                       for slot in definitions.keys() | locals_.keys()}
        state = stack, locals_, result
        if old != state:
            states[offset] = state
            queue.append(offset)

    if frame["formals"] and not frame["positional_locals"]:
        gap(0, "dynamic_parameter_binding")
        return nodes, [], calls, [], sorted(gaps), 0
    lines, line = {}, None
    for offset, _, _, operation, operand in code.values():
        if operation == "line":
            line = operand
        lines[offset] = line
    local_entry = {}
    for slot in range(1, max(frame["formals"], len(frame["locals"])) + 1):
        kind = "formal" if slot <= frame["formals"] else "initial_local"
        name = frame["locals"][slot - 1] if slot <= len(frame["locals"]) else None
        local_entry[slot] = frozenset([node(f"slot.{slot}", kind, slot=slot, name=name)])
    if code:
        enqueue(0, (), local_entry, frozenset())
    while queue:
        offset = queue.popleft()
        _, end, opcode, operation, operand = code[offset]
        before, local, result = states[offset]
        stack, local = list(before), local.copy()
        key = f"i{offset}"
        facts = dict(offset=offset, opcode=opcode, emitted_line=lines[offset])
        needed = {"binary": 2, "unary": 1, "write": 1, "discard": 1, "function_ref": 1,
                  "duplicate": 1, "branch": 1, "return": 1, "dynamic_write": 1}.get(operation, 0)
        if operation in ("array", "hash"):
            needed = operand * (2 if operation == "hash" else 1)
        elif operation in ("element", "mutate", "static_write"):
            needed = {"element": 2, "mutate": 3, "static_write": 1}[operation]
        if operation in ("call", "procedure", "send"):
            needed = operand + 2
        if needed > len(stack):
            gap(offset, "stack_operands")
            continue
        inputs = stack[-needed:] if needed else ()
        if needed:
            del stack[-needed:]
        if operation in ("literal", "block", "symbol", "call_symbol"):
            node(key, operation, operand=operand, **facts)
            stack.append(frozenset([key]))
            if operation == "call_symbol":
                stack.append(frozenset())
        elif operation in ("read", "write", "reference", "update", "update_push"):
            if operand not in local:
                gap(offset, "local_slot")
                continue
            node(key, operation, slot=operand, name=nodes[f"slot.{operand}"]["name"], **facts)
            if operation in ("read", "update", "update_push"):
                link(local[operand], key, "reaching_definition")
            if operation == "write":
                link(inputs[0], key)
            if operation in ("write", "update", "update_push"):
                if weak_formals and operand <= frame["formals"]:
                    # Other formals may point at the same caller cell.
                    for slot in range(1, frame["formals"] + 1):
                        local[slot] = local[slot] | frozenset([key])
                else:
                    local[operand] = frozenset([key])
            if operation in ("read", "reference", "update_push"):
                stack.append(frozenset([key]))
        elif operation in ("binary", "unary", "function_ref", "discard", "return", "branch"):
            node(key, operation, **facts)
            for values in inputs:
                link(values, key)
            if operation in ("binary", "unary", "function_ref"):
                stack.append(frozenset([key]))
            if operation == "return":
                returns.add(key)
                continue
            if operation == "branch":
                nodes[key]["successors"] = [end, offset + operand]
                enqueue(offset + operand, tuple(stack), local, result)
        elif operation in ("call", "procedure", "send"):
            node(key, "call_result" if operation != "send" else "dynamic_result",
                 calling_convention=operation, **facts)
            if operation == "send":
                link(inputs[1], key, "dynamic_receiver")
            actuals = []
            for ordinal, values in enumerate(inputs[2:], 1):
                actual = node(f"{key}.arg.{ordinal}", "actual", ordinal=ordinal, **facts)
                actuals.append(actual)
                link(values, actual)
            if any(nodes[value]["kind"] in ("reference", "block")
                   for values in inputs[2:] for value in values):
                missing = gap(offset, "call_side_effects")
                local = {slot: previous | frozenset([missing]) for slot, previous in local.items()}
            calls[key] = (inputs[0], actuals)
            if operation != "procedure":
                stack.append(frozenset([key]))
                result = frozenset()
            else:
                result = frozenset([key])
            if operation == "send" and end in code and code[end][3] == "discard":
                stack.pop()
                result = frozenset([key])
                end = code[end][1]
        elif operation in ("array", "hash", "element", "mutate", "static_read", "static_write"):
            node(key, operation, operand=operand, **facts)
            for index, values in enumerate(inputs):
                relation = "data"
                if operation in ("element", "mutate"):
                    roles = ("stored", "container", "index")
                    relation = roles[index - needed]
                elif operation in ("array", "hash"):
                    relation = "member"
                link(values, key, relation)
            if operation not in ("mutate", "static_write"):
                stack.append(frozenset([key]))
        elif operation == "duplicate":
            stack.extend((inputs[0], inputs[0]))
        elif operation == "jump":
            end = offset + operand
        elif operation == "end":
            node(key, "return_register", **facts)
            link(result, key, "return_register")
            returns.add(key)
            continue
        elif operation == "dynamic_read":
            stack.append(frozenset([gap(offset, "dynamic_binding_read")]))
        elif operation == "dynamic_write":
            link(inputs[0], gap(offset, "dynamic_binding_write"), "boundary")
        elif operation not in ("line", "metadata"):
            missing = gap(offset, f"opcode_{opcode}")
            for values in stack:
                link(values, missing, "boundary")
            continue
        enqueue(end, tuple(stack), local, result)
    return nodes, sorted(edges), calls, sorted(returns), sorted(gaps), len(code) - len(states)


def value_query(db, snapshot, ns, args, unit, members, answer):
    started = perf_counter()
    call_graph_ms = 0
    catalog = {project.token(ns, row["generation"], f"s{row['identity']}"): row for row in db.execute(
        "SELECT s.*,m.unit,m.profile AS recipe " + project.CATALOG + " ORDER BY m.unit,s.identity", (snapshot,))}
    roots = [identity for identity, row in catalog.items()
             if (identity == args.identity if args.identity else row["name"] == args.name.upper())
             and (not unit or unit == row["unit"]) and (not args.recipe or args.recipe == row["recipe"])]
    if len(roots) != 1:
        return dict(answer, state="ambiguous_symbol" if roots else "unknown_symbol", candidates=roots[:100])
    public = defaultdict(list)
    for identity, row in catalog.items():
        if not row["static"]:
            public[row["name"]].append(identity)
    build_selections = {}
    if args.build_context:
        graph_started = perf_counter()
        from call_graph import occurrences, destination

        for occurrence in occurrences(db, snapshot, ns, members, args.build_context, public, False):
            target, resolution = destination(ns, occurrence, catalog)
            if target and resolution == "build_selected":
                for emission in occurrence.get("emissions", ()):
                    build_selections[emission["id"]] = target
        call_graph_ms = milliseconds(graph_started)

    effects = args.action == "effects"
    hits = []
    summary_cache, loaded = {}, {}
    nodes, links, gap_ids = {}, [], []
    contexts, pending = {}, deque([(roots[0], ())])
    unreachable = 0

    def get_summary(identity):
        row = catalog[identity]
        generation = row["generation"]
        if generation not in loaded:
            raw, = db.execute("SELECT provenance FROM generation WHERE id=?", (generation,)).fetchone()
            loaded[generation] = json.loads(raw)
        evidence = loaded[generation]
        frame = evidence.get("value_frames", {}).get(str(row["identity"]))
        if frame is None:
            return None, evidence
        if identity not in summary_cache:
            if effects:
                from effects import local_summary
                summary_cache[identity] = local_summary(args, frame, identity, row["recipe"], hits, summarize)
            else:
                summary_cache[identity] = summarize(frame)
        return frame, evidence

    def prefix(identity, context):
        return identity + ".v." + (".".join(context) if context else "entry") + "."

    def add_gap(base, reason, **facts):
        key = f"{base}.missing.{reason}"
        nodes[key] = dict(id=key, kind="gap", first_missing=reason, **facts)
        gap_ids.append(key)
        return key

    def connect(source, target, kind, state="derived"):
        links.append((source, target, kind, state))

    while pending:
        identity, context = pending.popleft()
        base = prefix(identity, context)
        if base in contexts:
            continue
        row = catalog[identity]
        facts = dict(routine=identity, context=list(context), unit=row["unit"])
        contexts[base] = facts
        frame, evidence = get_summary(identity)
        if frame is None:
            add_gap(base, "final_instructions_unavailable", **facts)
            continue
        local_nodes, edges, calls, _, gaps, dead = summary_cache[identity]
        unreachable += dead
        for key, item in local_nodes.items():
            full = base + key
            nodes[full] = dict(id=full, **facts, **item)
        gap_ids.extend(base + key for key in gaps)
        for source, target, kind in edges:
            connect(base + source, base + target, kind, "possible" if kind == "reaching_definition" else "derived")
        emissions = {f"i{emission['final_offset']}": (ordinal, emission) for ordinal, emission in
                     enumerate(evidence.get("graph_emissions", ()))
                     if emission["owner"] == row["identity"] and emission["final_offset"] is not None
                     and "final_block" not in emission and emission["role"] == "call"}
        for key, (symbols, actuals) in calls.items():
            call = base + key
            target = None
            state = ("dynamic_dispatch" if nodes[call]["kind"] == "dynamic_result" else "call_occurrence")
            ordinal, emission = emissions.get(next(iter(symbols)) if len(symbols) == 1 else None, (None, None))
            if emission is not None:
                occurrence = project.token(ns, row["generation"], f"e{ordinal}")
                symbol = evidence["symbols"][str(emission["symbol"])]
                nodes[call].update(occurrence=occurrence, name=symbol["name"], site=emission["site"],
                                   origin=emission["origin"], symbol_offset=emission["final_offset"])
                if args.details and emission["origin"]:
                    from queries import graph_nodes

                    nodes[call]["origin_nodes"] = dict(graph_nodes(evidence["origin_graph"], emission["origin"]))
                roles = emission.get("actuals", ())
                for index, actual in enumerate(actuals):
                    if len(roles) == len(actuals):
                        argument = roles[index]
                        nodes[base + actual]["argument"] = argument
                        if args.details and argument["origin"]:
                            from queries import graph_nodes

                            nodes[base + actual]["origin_nodes"] = dict(
                                graph_nodes(evidence["origin_graph"], argument["origin"]))
                if symbol["target"] is not None:
                    target = project.token(ns, row["generation"], f"s{symbol['target']}")
                    state = "compiler_local"
                elif occurrence in build_selections:
                    target, state = build_selections[occurrence], "build_selected"
                elif not (symbol.get("local") or symbol.get("deferred")):
                    candidates = public[symbol["name"]]
                    nodes[call]["candidates"] = candidates
                    if len(candidates) == 1:
                        target, state = candidates[0], "possible_provider"
                    else:
                        state = "external_ambiguous" if candidates else "external_provider"
                else:
                    state = "native_or_dynamic_provider"
            if effects:
                nodes[call].update(resolution=state, target=target)
            if target not in catalog or len(context) == args.call_depth or len(contexts) + len(pending) >= 256:
                reason = ("context_budget" if target in catalog else state)
                gap = add_gap(call, reason, **facts)
                for actual in actuals:
                    connect(base + actual, gap, "boundary", "unresolved")
                if nodes[call]["kind"] in ("call_result", "dynamic_result"):
                    connect(gap, call, "boundary", "unresolved")
                continue
            callee, _ = get_summary(target)
            if callee is None or (callee["formals"] and not callee["positional_locals"]):
                reason = "callee_final_instructions_unavailable" if callee is None else "dynamic_parameter_binding"
                gap = add_gap(call, reason, **facts)
                for actual in actuals:
                    connect(base + actual, gap, "boundary", "unresolved")
                if nodes[call]["kind"] in ("call_result", "dynamic_result"):
                    connect(gap, call, "boundary", "unresolved")
                continue
            child = (*context, f"{row['generation']}-{row['identity']}-{key}")
            child_base = prefix(target, child)
            pending.append((target, child))
            if effects:
                nodes[call]["child"] = child_base
            for index in range(callee["formals"]):
                if index < len(actuals):
                    actual = base + actuals[index]
                else:
                    actual = f"{call}.missing_actual.{index + 1}"
                    nodes[actual] = dict(id=actual, kind="unsupplied_actual", ordinal=index + 1, **facts)
                connect(actual, child_base + f"slot.{index + 1}", "actual_to_formal", state)
            for actual in actuals[callee["formals"]:]:
                nodes[base + actual]["binding"] = "extra_variadic" if callee["variadic"] else "extra"
            if nodes[call]["kind"] in ("call_result", "dynamic_result"):
                for returned in summary_cache[target][3]:
                    connect(child_base + returned, call, "return_to_result", state)
                for missing in summary_cache[target][4]:
                    connect(child_base + missing, call, "boundary", "unresolved")
    construction = milliseconds(started)
    started = perf_counter()
    if effects:
        from effects import project_effects
        return project_effects(db, args, answer, roots[0], catalog, contexts, loaded, nodes, links,
                               hits, construction, call_graph_ms)
    root = args.value
    if root and root not in nodes:
        return dict(answer, state="unknown_value", entry=roots[0])
    rows, processed, truncation = [], 0, None
    if root:
        adjacency = defaultdict(list)
        for source, target, kind, state in links:
            pair = (source, target) if args.direction == "forward" else (target, source)
            edge_id = digest([source, target, kind])[:24]
            adjacency[pair[0]].append((pair[1], edge_id, source, target, kind, state))
        queue = deque([(root, ())])
        visited = {root}
        while queue and processed < args.edge_budget:
            item, path = queue.popleft()
            for neighbor, ordinal, source, target, kind, state in adjacency[item]:
                if len(path) == args.depth:
                    truncation = truncation or "depth"
                    break
                if processed == args.edge_budget:
                    truncation = "edge_budget"
                    break
                processed += 1
                trail = (*path, ordinal)
                rows.append(dict(id=ordinal, source=nodes[source], target=nodes[target],
                                 relation=kind, state=state, path=trail))
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, trail))
        if any(adjacency[item] for item, _ in queue):
            truncation = "edge_budget"
    else:
        rows = list(nodes.values())
    page = rows[args.offset:args.offset + args.limit]
    return dict(answer, entry=roots[0], value=nodes.get(root), rows=page, observed=len(rows),
                next_offset=args.offset + len(page) if args.offset + len(page) < len(rows) else None,
                truncated=truncation, gaps_observed=len(gap_ids),
                gaps=[nodes[key] for key in gap_ids[:args.limit]],
                pruned_instructions=unreachable, support="bounded_may_flow",
                construction_ms=construction, build_relationship_ms=call_graph_ms,
                traversal_ms=milliseconds(started),
                summaries=len(summary_cache), contexts=len(contexts), generations_read=len(loaded),
                process_peak_rss_kib=getrusage(RUSAGE_SELF).ru_maxrss)
