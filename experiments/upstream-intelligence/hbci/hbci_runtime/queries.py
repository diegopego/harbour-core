"""Compact projections over a pinned project snapshot."""
from contextlib import closing
from itertools import islice
import json
import os
from subprocess import SubprocessError
from time import perf_counter

import project
from authority import selector
from live import Validation, digest, milliseconds, rows_at
from transport import require
from workspace import contained, discover, release


def selection(db, snapshot, namespace, args, unit, name, identity):
    generation, native_id = None, None
    if identity:
        prefix, gen, key = identity.split(":", 2)
        require(prefix == namespace[:12] and gen.isdigit(), "identidade fora do índice")
        generation, native_id = int(gen), key
    filters = ["m.snapshot=?", "m.generation IS NOT NULL"]
    values = [snapshot]
    for column, value in (("unit", unit), ("generation", generation), ("profile", args.recipe)):
        if value is not None:
            filters.append(f"m.{column}=?")
            values.append(value)
    members = db.execute("SELECT m.* FROM project_member m WHERE " + " AND ".join(filters) +
                         " ORDER BY m.unit", values).fetchall()
    by_id = {m["generation"]: m for m in members}
    return members, by_id, generation, native_id


def local_items(db, snapshot, ns, args, root, members, gen, native_id, name):
    action = args.action
    at = args.at
    if at:
        at = (str(contained(root, at[0])), int(at[1]), int(at[2]))
        require(at[1] > 0 and at[2] > 0, "linha e coluna devem ser positivas")
    hits, reasons = [], set()
    libraries = ("declaration", "scope") if action == "definition" else ("declaration",)
    for member in members:
        g = member["generation"]
        if at:
            for table in (*libraries, "reference", "invocation"):
                for row in rows_at(db, table, g, at):
                    hits.append((table, row))
            reasons.update(row["reason"] for row in rows_at(db, "position_gap", g, at))
        else:
            for table in libraries:
                if native_id:
                    if native_id.startswith("s") != (table == "scope") or not native_id.removeprefix("s").isdigit():
                        continue
                    condition, value = "identity", int(native_id.removeprefix("s"))
                elif name:
                    condition, value = "name", name
                else:
                    continue
                hits.extend((table, row) for row in db.execute(
                    f"SELECT * FROM {table} WHERE generation=? AND {condition}=? ORDER BY identity", (g, value)))

    options = {}
    for table, row in hits:
        g = row["generation"]
        if table in ("declaration", "reference"):
            declaration = db.execute("SELECT * FROM declaration WHERE generation=? AND identity=?",
                                     (g, row["identity"])).fetchone()
            key = project.token(ns, g, declaration["identity"])
            item = dict(id=key, module=g, name=declaration["name"], kind=declaration["category"],
                        site=project.site(declaration), conclusion="declaration_proven")
            if args.details:
                item.update(owner=project.token(ns, g, f"s{declaration['owner_id']}"),
                            occurrence=project.site(row), initialization=declaration["initialization"])
            options[key] = item
        elif table == "scope":
            item = project.catalog_row(row, ns)
            item["conclusion"] = "declaration_proven" if item["site"] else "incomplete_origin"
            options[item["id"]] = item
        else:
            key = project.token(ns, g, digest(project.site(row))[:20])
            for item in project.relation_rows(db, snapshot, ns, "uses", row["name"],
                                              None, key, args.details, args.build_context):
                options[key] = item
    if native_id and gen and not options and len(native_id) == 20 and action == "definition":
        for item in project.relation_rows(db, snapshot, ns, "uses", name, None, args.identity,
                                          args.details, args.build_context):
            options[item["id"]] = item
    if len(options) != 1:
        return list(options.values()), dict(resolution="ambiguous" if options else "unknown",
                                            reasons=sorted(reasons))
    item, = options.values()
    if action == "definition" or item["conclusion"] != "declaration_proven":
        if item.get("target") and item["conclusion"] == "local_compiler":
            target = int(item["target"].rsplit(":s", 1)[1])
            scope = db.execute("SELECT * FROM scope WHERE generation=? AND identity=?",
                               (item["module"], target)).fetchone()
            item["destination"] = project.catalog_row(scope, ns)
        return [item], {}
    g = item["module"]
    key = int(item["id"].rsplit(":", 1)[1])
    rows = db.execute("SELECT * FROM reference WHERE generation=? AND identity=? ORDER BY file,start,end",
                      (g, key))
    def references():
        for row in rows:
            ref = dict(id=item["id"], module=g, site=project.site(row), access=row["access"])
            if args.details:
                ref.update(owner=project.token(ns, g, f"s{row['owner_id']}"),
                           events=json.loads(row["native_events"]), captures=json.loads(row["captures"]))
            yield ref
    return references(), dict(declaration=item)


def include_rows(db, root, members, args):
    selected = os.path.normpath(root / args.header) if args.header else None
    for member in members:
        generation = member["generation"]
        raw, = db.execute("SELECT provenance FROM generation WHERE id=?", (generation,)).fetchone()
        evidence = json.loads(raw)
        if "openings" not in evidence:
            yield dict(module=generation, kind="unavailable", reason="snapshot anterior aos eventos de inclusão")
            continue
        chains, shortest = {None: []}, {}
        rows = []
        for ordinal, event in enumerate(evidence["openings"], 1):
            path = event["file"]
            chain = [*chains[event["parent"]], path]
            if event["kind"] == "open":
                chains[event["entry"]] = chain
            else:
                if args.all_openings and (selected is None or selected == os.path.normpath(path)):
                    rows.append(dict(event, module=generation, ordinal=ordinal, chain=chain))
                continue
            if event["parent"] is None and not path.lower().endswith(".ch"):
                continue
            key = os.path.normpath(path)
            if selected is not None and selected != key:
                continue
            row = dict(event, module=generation, ordinal=ordinal, chain=chain)
            rows.append(row)
            if key not in shortest or len(chain) < len(shortest[key]["chain"]):
                shortest[key] = row
        if args.all_openings:
            yield from rows
        else:
            yield from sorted(shortest.values(), key=lambda row: row["ordinal"])


def provenance_rows(db, members):
    for member in members:
        generation = member["generation"]
        raw, = db.execute("SELECT provenance FROM generation WHERE id=?", (generation,)).fetchone()
        yield generation, json.loads(raw)


def pp_call(ns, generation, call):
    return dict(call, module=generation, owner=project.token(ns, generation, f"s{call['owner']}"),
                target=project.token(ns, generation, f"s{call['target']}") if call["target"] else None)


def pp_call_rows(db, ns, members, name, kind):
    for generation, evidence in provenance_rows(db, members):
        if "pp_calls" not in evidence:
            yield dict(module=generation, position="unavailable", reason="snapshot anterior à observação de chamadas do PP")
            continue
        for call in evidence["pp_calls"]:
            if (name and call["name"] != name) or (kind and call["kind"] != kind):
                continue
            yield pp_call(ns, generation, call)


def graph_nodes(graph, root):
    todo, seen = [root], set()
    while todo:
        node_id = todo.pop()
        if not node_id or node_id in seen:
            continue
        node = graph.get(str(node_id))
        if node is None:
            continue
        seen.add(node_id)
        yield node_id, node
        todo.extend(reversed(node.get("inputs", [])))


def rule_index(timeline):
    rules = {event["rule"]: event for event in timeline if event["action"] in ("install", "preexisting")}
    expansions = {event["expansion"]: event for event in timeline if event["action"] == "expand"}
    return rules, expansions


def origin_rows(db, members, start, details):
    for generation, evidence in provenance_rows(db, members):
        graph = evidence["origin_graph"]
        rules, expansions = rule_index(evidence.get("rule_timeline", []))
        expanded = set()
        for identity, node in graph_nodes(graph, start):
            row = dict(node, node=identity, module=generation)
            if "expansion" in node:
                expansion = expansions[node["expansion"]]
                expanded.add(node["expansion"])
                rule = rules[expansion["rule"]]
                row.update(rule=rule["rule"], name=rule["name"], exact=expansion["exact"],
                           rule_site=graph.get(str(rule["origin"])))
            yield row
        if details:
            for expansion in sorted(expanded):
                for preview in evidence.get("pp_previews", {}).get(str(expansion), []):
                    yield dict(preview, module=generation, expansion=expansion)


def pp_impact_rows(db, ns, root, members, args):
    header = os.path.normpath(root / args.header)
    for generation, evidence in provenance_rows(db, members):
        if "pp_calls" not in evidence:
            yield dict(module=generation, kind="unavailable", reason="snapshot anterior à trilha de expansão")
            continue
        if any(event["kind"] == "open" and os.path.normpath(event["file"]) == header
               for event in evidence["openings"]):
            yield dict(module=generation, kind="include", file=header, impact="possible")
        graph = evidence["origin_graph"]
        rules, expansions = rule_index(evidence["rule_timeline"])
        selected = {}
        for identity, rule in rules.items():
            site = graph.get(str(rule["origin"]))
            if (site and site["kind"] == "physical" and os.path.normpath(site["file"]) == header and
                    site["line"] == args.line and (args.column is None or site["column"] == args.column)):
                selected[identity] = site
        observed = {identity for identity, event in expansions.items() if event["rule"] in selected}
        for identity in sorted(observed):
            expansion = expansions[identity]
            rule = expansion["rule"]
            yield dict(expansion, module=generation, kind="expansion", impact="observed",
                       rule_site=selected[rule], name=rules[rule]["name"],
                       trigger=graph.get(str(expansion["origin"])))
        if not observed:
            continue
        for call in evidence["pp_calls"]:
            inherited = sorted({node.get("expansion") for _, node in graph_nodes(graph, call["origin"])} & observed)
            if inherited:
                yield dict(pp_call(ns, generation, call), impact="observed", expansions=inherited)


def rule_rows(db, members, name):
    for generation, evidence in provenance_rows(db, members):
        if "rule_timeline" not in evidence:
            yield dict(module=generation, action="unavailable", reason="snapshot anterior à observação de regras")
            continue
        definitions, _ = rule_index(evidence["rule_timeline"])
        graph = evidence["origin_graph"]
        for ordinal, event in enumerate(evidence["rule_timeline"], 1):
            definition = definitions[event["rule"]]
            if name and selector(definition["name"]) != name:
                continue
            yield dict(event, module=generation, ordinal=ordinal, name=definition["name"],
                       category=definition["category"], site=graph.get(str(event["origin"])),
                       rule_site=graph.get(str(definition["origin"])))


def variable_rows(db, namespace, members, name, alias, fields):
    for generation, evidence in provenance_rows(db, members):
        if "dynamic_variables" not in evidence:
            yield dict(module=generation, kind="unavailable", reason="transporte anterior à observação dinâmica")
            continue
        for row in evidence["dynamic_variables"]:
            scope = row.get("scope")
            if name and selector(row["name"]) != name:
                continue
            if alias is not None and (row.get("alias") is None or selector(str(row["alias"])) != selector(alias)):
                continue
            owner = row["owner"]
            yield dict(row, module=generation, native_scope=scope, scope_label=None,
                       owner=project.token(namespace, generation, f"s{owner}") if owner else None,
                       runtime_target=None,
                       reason="decisão compilada; armazenamento depende do contexto em execução")


def inventory(db, ns, args, members, name, gen, native_id):
    for member in members:
        g = member["generation"]
        if args.action in ("dependencies", "explain"):
            if args.action == "explain":
                row = db.execute("SELECT recipe,provenance FROM generation WHERE id=?", (g,)).fetchone()
                provenance = json.loads(row["provenance"])
                yield dict(module=g, coverage="partial", gaps=provenance["gaps"],
                           counts=provenance["counts"], **(dict(recipe=json.loads(row["recipe"]),
                           provenance=provenance) if args.details else {}))
            else:
                if args.build_context and args.build_context["generation"] == g:
                    build = args.build_context
                    if build["state"] in ("atual", "histórico"):
                        dependencies = {path for obj in build["payload"]["objects"] for path in obj["dependencies"]}
                        yield from (dict(module=g, file=path, kind="c_input") for path in sorted(dependencies))
                for row in db.execute("SELECT file,revision FROM dependency WHERE generation=? ORDER BY file", (g,)):
                    yield dict(module=g, file=row["file"], kind="harbour_input",
                               **(dict(revision=row["revision"]) if args.details else {}))
                if args.details:
                    for row in db.execute("SELECT path,errno FROM missing WHERE generation=? ORDER BY ordinal", (g,)):
                        yield dict(module=g, file=row["path"], kind="harbour_search_miss", errno=row["errno"])
        elif args.action == "symbols":
            for row in db.execute("SELECT * FROM declaration WHERE generation=? AND "
                                  "(? IS NULL OR name=?) AND (? IS NULL OR identity=?) "
                                  "ORDER BY file,start", (g, name, name, native_id, native_id)):
                yield dict(id=project.token(ns, g, row["identity"]), module=g, name=row["name"],
                           kind=row["category"], site=project.site(row),
                           owner=project.token(ns, g, f"s{row['owner_id']}"))
        else:
            for row in db.execute("SELECT c.*,d.name,d.file,d.start,d.end,d.line,d.column_number "
                                  "FROM capture c JOIN declaration d ON d.generation=c.generation AND "
                                  "d.identity=c.target WHERE c.generation=? AND (? IS NULL OR name=?) "
                                  "AND (? IS NULL OR c.target=?) ORDER BY c.identity",
                                  (g, name, name, native_id, native_id)):
                yield dict(module=g, name=row["name"], slot=row["slot"], emitted_slot=row["emitted_slot"],
                           holder=project.token(ns, g, f"s{row['holder']}"),
                           target=project.token(ns, g, row["target"]), site=project.site(row))


def context_for_build(db, area, snapshot, identity, history):
    from bridge import replay_changes

    record = db.execute("SELECT * FROM build_evidence WHERE id=? AND snapshot=? AND kind='native'",
                        (identity, snapshot)).fetchone()
    require(record, "contexto nativo ausente no snapshot")
    payload = json.loads(record["payload"])
    if record["generation"] is None:
        from product import ORIGIN
        inputs = json.loads(record["inputs"])
        require(payload["origin"] == ORIGIN and identity == digest([snapshot, "native", None, payload, inputs]),
                "recibo final divergente")
        return dict(id=identity, generation=None, payload=payload, state="historical_capture",
                    changed=project.changed_inputs(inputs))
    changed = [] if history else project.changed_inputs(json.loads(record["inputs"])) or replay_changes(area, payload)
    state = "histórico" if history else "desatualizado" if changed else "atual"
    return dict(id=identity, generation=record["generation"], payload=payload, state=state, changed=changed)


def query(area, root, view, config, args):
    started = perf_counter()
    unit = str(contained(root, args.unit)) if args.unit else None
    name = selector(args.name) if args.name else None
    history = args.snapshot is not None
    action = args.action
    with closing(project.open_project(area)) as db:
        db.execute("BEGIN")
        snapshot = project.snapshot_of(db, str(root), view, args.snapshot)
        answer = dict(project=str(root), profile=view, snapshot=snapshot, coverage="partial",
                      observed=0, rows=[], next_offset=None)
        if snapshot is None:
            return dict(answer, state="unknown", reasons=["perfil sem snapshot"])
        require(args.expect_snapshot is None or args.expect_snapshot == snapshot, "snapshot mudou entre páginas")
        ns = db.execute("SELECT namespace FROM project_schema").fetchone()[0]
        context = json.loads(db.execute("SELECT context FROM project_run WHERE id=?", (snapshot,)).fetchone()[0])
        diagnostics, validation = [], Validation()
        members = project.members_of(db, snapshot)
        metadata = {m["generation"]: m for m in members if m["generation"] is not None}
        global_stale = False
        if not history:
            try:
                now, _ = discover(root, config)
                global_stale = (now != context["discovery"] or
                                context.get("compiler_release") != release()["release"])
            except (ValueError, OSError, SubprocessError) as exc:
                global_stale = True
                diagnostics.append(dict(state="stale", reason=str(exc)))
            if global_stale:
                diagnostics.append(dict(state="stale", reason="HEAD, configuração, instalação ou conjunto de unidades mudou"))
        for member in members:
            if member["generation"] is None:
                diagnostics.append(dict(unit=member["unit"], state="refused", reason=member["diagnostic"]))
            elif not history:
                state, reason = project.generation_state(db, member["generation"], validation)
                if state != "atual":
                    diagnostics.append(dict(unit=member["unit"], state="stale", reason=reason))
        refusal = context.get("selection_counts", {}).get("project_refusal")
        if refusal:
            diagnostics.append(dict(state="refused", reason=refusal))
        stale = any(d["state"] == "stale" for d in diagnostics)
        answer.update(state="historical" if history else "stale" if stale else "current",
                      summary=context.get("selection_counts", context["discovery"].get("counts", {})) | dict(accepted=len(metadata),
                      refused=len(members) - len(metadata)), diagnostics=diagnostics[:args.limit],
                      diagnostics_observed=len(diagnostics))
        if args.details:
            answer["context"] = context
        if stale and action not in ("status", "builds", "impact"):
            return dict(answer, next_command="hbci update")
        # Build identities are separate from compiler IDs.
        semantic_id = None if action == "builds" else args.identity
        picked, by_id, gen, native_id = selection(db, snapshot, ns, args, unit, name, semantic_id)
        if action == "rename-preview":
            import preview
            return preview.query(db, area, root, config, ns, picked, args, native_id, answer, context)
        if action == "product-provider":
            import product
            return product.query(db, root, ns, picked, args, native_id, answer)
        if action == "registration":
            import registration
            require(not args.identity or picked, "identidade de geração obsoleta")
            return registration.query(db, root, ns, picked, args, native_id, answer)
        if action in ("expression-origin", "call-relations"):
            require(action != "call-relations" or not args.identity or picked, "identidade de geração obsoleta")
            import expression_origin
            return expression_origin.query(db, root, ns, picked, args, native_id, answer)
        if action == "declared-type":
            import declared_type
            return declared_type.query(db, root, ns, picked, args, native_id, answer)
        if action in ("path", "call-graph", "value-flow", "effects") and gen is not None and gen not in metadata:
            other_profiles = [row[0] for row in db.execute(
                "SELECT DISTINCT r.view FROM project_member m JOIN project_run r ON r.id=m.snapshot "
                "WHERE r.project=? AND r.view<>? AND m.generation=? ORDER BY r.view",
                (str(root), view, gen))]
            if other_profiles:
                return dict(answer, state="profile_mismatch", diagnostics=[dict(
                    state="profile_mismatch", requested=view, profiles=other_profiles,
                    reason="a identidade pertence a uma geração de outro perfil")],
                    diagnostics_observed=1)
            return dict(answer, state="generation_missing", diagnostics=[dict(
                state="generation_missing", reason="a geração da identidade não integra este snapshot")],
                diagnostics_observed=1)
        args.build_context = context_for_build(db, area, snapshot, args.build, history) if args.build else None
        if args.build_context:
            build = args.build_context
            require(build["generation"] is not None, "use product-provider com esta construção")
            answer["build"] = {key: build[key] for key in ("id", "state", "changed")}
        if action == "audit":
            from audit import collect
            return collect(db, ns, picked, args, answer)
        if action in ("classes", "fields", "rename", "value-flow", "effects"):
            gap = {"classes": "authority.class_registration", "fields": "authority.alias",
                   "rename": "authority.rebinding"}.get(action, "authority.stack")
            answer.update(gaps=[gap], gaps_observed=1, first_missing=gap,
                          entry=dict(name=name, identity=args.identity), truncated=True)
            if action == "rename":
                answer.update(decision="refused", rule=gap, location=args.at, alternatives=[],
                              evidence={}, action="Requer revalidação de vínculos pelo compilador.")
            return answer
        if action == "dispatch":
            import dispatch
            return dispatch.query(db, ns, list(metadata.values()), args, answer)
        if action in ("messages", "variables"):
            answer["gaps"] = ["authority.class_registration" if action == "messages" else "authority.alias"]
        if action == "call-graph":
            from call_graph import graph_query

            return graph_query(db, snapshot, ns, args, unit, list(metadata.values()), answer)
        extra = {}
        sql_count = None
        if action == "status":
            rows = (dict(unit=m["unit"], module=m["generation"], recipe=m["profile"],
                         state="refused" if m["generation"] is None else "accepted",
                         **(dict(reason=m["diagnostic"]) if m["diagnostic"] else {}))
                    for m in members if not unit or m["unit"] == unit)
        elif action in ("definition", "references"):
            rows, extra = local_items(db, snapshot, ns, args, root, picked, gen, native_id, name)
        elif action == "path":
            from path_query import path_rows

            rows = path_rows(db, snapshot, ns, args, root, picked, gen, native_id, name)
        elif action == "pp-origin":
            rows = origin_rows(db, picked, args.node, args.details)
        elif action == "pp-impact":
            rows = pp_impact_rows(db, ns, root, picked, args)
        elif action == "pp-calls":
            rows = pp_call_rows(db, ns, picked, name, args.kind)
        elif action == "rules":
            rows = rule_rows(db, picked, name)
        elif action == "includes":
            rows = include_rows(db, root, picked, args)
        elif action in ("variables", "fields"):
            rows = variable_rows(db, ns, picked, name, getattr(args, "alias", None), action == "fields")
        elif action in ("symbols", "captures", "dependencies", "explain"):
            rows = inventory(db, ns, args, picked, name, gen, native_id)
        else:
            what = {"callers": "incoming", "callees": "outgoing"}.get(action, action)
            relation_id = semantic_id
            if what in ("uses", "incoming", "outgoing"):
                sql_page = None
                if not relation_id or what == "outgoing":
                    sql, params = project.relation_filter(snapshot, ns, what, name, unit, relation_id,
                                                          args.kind, args.recipe)
                    sql_count = db.execute("SELECT count(*)" + sql, params).fetchone()[0]
                    sql_page = (args.limit, args.offset)
                rows = project.relation_rows(db, snapshot, ns, what, name, unit, relation_id,
                                             args.details, args.build_context, kind=args.kind,
                                             recipe=args.recipe, page=sql_page)
            else:
                rows = project.observation_rows(db, snapshot, ns, what, name, unit, relation_id,
                                                args.details, picked, args.build_context, root, args)
            if action == "builds":
                def builds(records):
                    for row in records:
                        if row["kind"] == "native":
                            evidence = context_for_build(db, area, snapshot, row["id"], history)
                            row.update(state=evidence["state"], changed=evidence["changed"])
                        else:
                            row["state"] = "historical_capture"
                        yield row
                rows = builds(rows)
            if args.kind:
                rows = (row for row in rows if row.get("kind") == args.kind)
            if args.recipe:
                rows = (row for row in rows if row.get("module") in by_id)
        iterator = iter(rows)
        if sql_count is None:
            skipped = sum(1 for _ in islice(iterator, args.offset))
            result = list(islice(iterator, args.limit))
            count = skipped + len(result) + sum(1 for _ in iterator)
        else:
            count = sql_count
            result = list(iterator)
        used = {row.get("module") for row in result}
        for row in [*result, *([extra["declaration"]] if "declaration" in extra else [])]:
            used.add(row.get("module"))
            used.update(int(identity.split(":", 2)[1]) for identity in row.get("candidates", []))
            selection_info = row.get("link", {}).get("selection") or {}
            used.add(selection_info.get("provider_generation"))
        answer.update(extra, observed=count, returned=len(result), rows=result,
                      next_offset=args.offset + args.limit if count > args.offset + args.limit else None,
                      modules={g: dict(unit=metadata[g]["unit"], **(dict(recipe=metadata[g]["profile"])
                                      if args.details else {})) for g in sorted(used & metadata.keys())},
                      query_ms=milliseconds(started))
        if not result and count == 0:
            answer["empty"] = "nenhum resultado observado neste recorte"
            answer["next_command"] = "hbci builds --details" if action == "packages" else "hbci status --details"
        return answer
