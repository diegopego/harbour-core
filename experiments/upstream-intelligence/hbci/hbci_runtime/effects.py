"""Bounded projection of the value graph. No runtime identity is inferred."""
from collections import defaultdict, deque
import json
import os
from resource import RUSAGE_SELF, getrusage
from tempfile import NamedTemporaryFile
from time import perf_counter

from live import digest, milliseconds


def branch_paths(frame):
    """One CFG witness, without assuming that a branch predicate is feasible."""
    code = {ins[0]: ins for ins in frame["instructions"]}
    paths = {0: []}
    queue = deque([0])
    while queue:
        pc = queue.popleft()
        if pc not in code:
            continue
        _, end, _, op, operand = code[pc]
        if op in ("unsupported", "end", "return"):
            continue
        successors = [pc + operand] if op == "jump" else [end]
        if op == "branch":
            successors.append(pc + operand)
        for target in successors:
            if target not in paths:
                paths[target] = paths[pc] + [[pc, target]] if op == "branch" else paths[pc]
                queue.append(target)
    return paths


def local_summary(args, frame, identity, recipe, hits, summarize):
    # The local equation has no provider decisions. Recompose calls every time.
    key = digest(["effects-2", identity, recipe, frame])
    path = args.summary_dir / (key + ".json")
    if not args.fresh and path.is_file():
        try:
            envelope = json.loads(path.read_bytes())
            payload = envelope["payload"]
            if envelope["seal"] == digest([key, payload]):
                hits.append(identity)
                return payload
        except (ValueError, KeyError, TypeError, OSError):
            pass
    nodes, edges, calls, returns, gaps, dead = summarize(frame, weak_formals=True)
    calls = {k: [sorted(symbols), actuals] for k, (symbols, actuals) in calls.items()}
    paths = branch_paths(frame)
    prefix = set()
    for offset, _, _, op, _ in frame["instructions"]:
        if op in ("unsupported", "jump", "branch", "return", "end", "call", "send", "procedure"):
            break
        prefix.add(offset)
    for node in nodes.values():
        if "offset" in node:
            node["prefix"] = node["offset"] in prefix
            node["branches"] = paths.get(node["offset"])
    payload = [nodes, edges, calls, returns, gaps, dead]
    if not args.fresh:
        path.parent.mkdir(exist_ok=True, mode=0o700)
        with NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as tmp:
            json.dump(dict(payload=payload, seal=digest([key, payload])), tmp)
        os.replace(tmp.name, path)
    return payload


def project_effects(db, args, answer, entry, catalog, contexts, loaded, nodes, links,
                    hits, construction, build_ms):
    from queries import variable_rows

    started = perf_counter()
    incoming = defaultdict(list)
    for source, target, relation, state in links:
        incoming[target].append((source, relation, state))
    parents = {n["child"]: n for n in nodes.values() if "child" in n}
    rows = []
    dynamic = defaultdict(list)
    for fact in variable_rows(db, entry.split(":")[0], [{"generation": g} for g in loaded], None, None, False):
        dynamic[fact.get("owner")].append(fact)

    def origins(key, stop_at_formal=False):
        # Stop at constructors and unknown boundaries. Only alias-preserving
        # transfers (plus containment for nested writes) may connect identities.
        pending, seen, result = [key], set(), set()
        while pending:
            current = pending.pop()
            if current in seen:
                continue
            seen.add(current)
            node = nodes[current]
            if stop_at_formal and node["kind"] == "formal":
                result.add(current)
                continue
            if node["kind"] in ("array", "hash", "block", "reference", "gap", "dynamic_result"):
                result.add(current)
                continue
            if node["kind"] in ("literal", "binary", "unary", "update", "update_push"):
                continue
            sources = [s for s, rel, _ in incoming[current] if rel not in ("index", "dynamic_receiver")]
            if not sources and node["kind"] != "return_register":
                result.add(current)
            pending.extend(sources)
        return sorted(result)

    def cell(key):
        node = nodes[key]
        return key.rsplit(".", 1)[0] + ".slot." + str(node["slot"])

    def bindings(slot):
        # By-value formals start a fresh cell. Forwarding @formal follows
        # the caller only when the actual itself was a reference.
        pending, seen, result = [slot], set(), set()
        while pending:
            current = pending.pop()
            if current in seen:
                continue
            seen.add(current)
            actuals = [s for s, rel, _ in incoming[current] if rel == "actual_to_formal"]
            if not actuals:
                result.add(current)
            for actual in actuals:
                if not incoming[actual]:
                    result.add(current)
                for source, _, _ in incoming[actual]:
                    if nodes[source]["kind"] == "reference":
                        pending.append(cell(source))
                    else:
                        result.add(current)
        return sorted(result)

    def emit(effect, node, certainty="possible", **facts):
        base = node["id"].split(".v.")[0] + ".v." + (".".join(node["context"]) or "entry") + "."
        chain = []
        while base in parents:
            call = parents[base]
            chain.append(dict(id=call["id"], name=call.get("name"), resolution=call["resolution"],
                              occurrence=call.get("occurrence"), site=call.get("site"),
                              branches=call.get("branches")))
            base = call["id"].rsplit(".", 1)[0] + "."
        chain.reverse()
        gap = next((c["id"] for c in chain if c["resolution"] == "possible_provider"), None)
        row = dict(effect=effect, certainty=certainty, routine=node["routine"],
                   function=catalog[node["routine"]]["name"], unit=node["unit"], path=chain,
                   source=node["id"], offset=node.get("offset"), line=node.get("emitted_line"),
                   name=node.get("name"), branches=node.get("branches"), **facts)
        if gap:
            if "first_missing" in row:
                row["local_gap"] = row["first_missing"]
            row["first_missing"] = "link_selection"
            row["missing_at"] = gap
        row["id"] = digest(row)[:24]
        rows.append(row)

    for base, context in contexts.items():
        routine = context["routine"]
        declaration = catalog[routine]
        anchor = dict(context, id=base + "scope")
        for fact in dynamic[routine]:
            emit("external", dict(anchor, name=fact.get("name")), binding=fact, storage="unknown")
        for capture in db.execute(
                "SELECT c.*,d.name,d.file,d.line FROM capture c JOIN declaration d "
                "ON d.generation=c.generation AND d.identity=c.target WHERE d.generation=? AND d.owner_id=?",
                (declaration["generation"], declaration["identity"])):
            emit("capture", dict(anchor, name=capture["name"]), binding=dict(capture), environment=base)

    aliases = defaultdict(set)
    for key, node in nodes.items():
        if node["kind"] == "write" and node.get("name"):
            for origin in origins(key):
                aliases[origin].add(node["name"])

    for key, n in nodes.items():
        kind = n["kind"]
        certainty = "mandatory" if not n["context"] and n.get("prefix") else "possible"
        if kind in ("read", "write", "update", "update_push", "reference"):
            slot = cell(key)
            destinations = bindings(slot)
            names = [nodes[d].get("name") for d in destinations]
            info = dict(cell=slot, targets=destinations, target_names=names,
                        storage="possible" if len(destinations) != 1 or n["context"] or
                        nodes[slot]["kind"] == "formal" else "certain")
            if kind in ("read", "update", "update_push"):
                emit("read", n, certainty, **info)
            if kind in ("write", "update", "update_push"):
                emit("write", n, certainty, mode="assignment", **info)
                if nodes[slot]["kind"] == "formal":
                    emit("argument", n, ordinal=n["slot"], mode="assignment",
                         caller_visible=any(d != slot for d in destinations) if n["context"] else None, **info)
                if kind == "write":
                    sources = origins(key)
                    if sources:
                        emit("alias", n, origins=sources, **info)
                        emit("store", n, origins=sources, **info)
            if kind == "reference":
                emit("alias", n, certainty, mode="reference", **info)
        elif kind in ("array", "hash", "block"):
            emit("create", n, site=key, allocation=kind, runtime_identity=None,
                 members=sorted(s for s, rel, _ in incoming[key] if rel == "member"))
        elif kind == "mutate":
            sources = origins(key)
            names = sorted({name for s in sources for name in aliases[s]})
            emit("write", n, mode="reachable_content", origins=sources, target_names=names,
                 storage="unknown", index="unknown", container_inputs=[
                     s for s, rel, _ in incoming[key] if rel == "container"])
            for source in origins(key, stop_at_formal=True):
                if nodes[source]["kind"] == "formal":
                    emit("argument", n, mode="reachable_content", ordinal=nodes[source]["slot"], origin=source)
        elif kind in ("static_read", "static_write"):
            emit("external", n, operation=kind, static_slot=n["operand"])
            if kind == "static_write" and origins(key):
                emit("escape", n, route=kind, origins=origins(key))
        elif kind == "actual":
            sources = origins(key)
            emit("pass", n, ordinal=n["ordinal"], origins=sources)
            consumer = nodes[key.rsplit(".arg.", 1)[0]]
            if ("child" not in consumer or consumer.get("resolution") == "possible_provider") and sources:
                emit("escape", n, route="unresolved_call", origins=sources)
        elif kind in ("return", "return_register"):
            if origins(key):
                emit("escape", n, route=kind, origins=origins(key))
        elif kind in ("call_result", "dynamic_result"):
            emit("call", n, resolution=n["resolution"], target=n["target"], site=n.get("site"),
                 symbol_offset=n.get("symbol_offset"), occurrence=n.get("occurrence"))
            if kind == "dynamic_result":
                receivers = [s for s, rel, _ in incoming[key] if rel == "dynamic_receiver"]
                emit("invoke", n, "unknown", receivers=receivers, first_missing="receiver_body",
                     receiver_origins=sorted({origin for r in receivers for origin in origins(r)}))
            if n["resolution"] == "possible_provider":
                emit("unknown", n, "unknown", first_missing="link_selection")
        elif kind == "gap":
            emit("unknown", n, "unknown", first_missing=n["first_missing"])
    elapsed = milliseconds(started)
    started = perf_counter()
    gaps = [r for r in rows if r["effect"] == "unknown"]
    filtered = [r for r in rows if (not args.effect or args.effect == r["effect"]) and
                (not args.variable or args.variable.upper() in [r["name"], *r.get("target_names", [])])]
    page = filtered[args.offset:args.offset + args.limit]
    end = args.offset + len(page)
    return dict(answer, entry=entry, rows=page, observed=len(filtered),
                next_offset=end if end < len(filtered) else None, gaps=gaps[:args.limit],
                gaps_observed=len(gaps), truncated="context_budget" if any(
                    r.get("local_gap", r["first_missing"]) == "context_budget" for r in gaps) else None,
                support="bounded_effects", summaries_reused=len(hits), construction_ms=construction,
                build_relationship_ms=build_ms, composition_ms=elapsed, traversal_ms=milliseconds(started),
                process_peak_rss_kib=getrusage(RUSAGE_SELF).ru_maxrss)
