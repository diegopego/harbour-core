"""Project views over validated, independently reusable Harbour generations."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import shutil
from time import perf_counter
from uuid import uuid4

from build import LAB, sha
from live import (Validation, canonical, collect, db_open, digest, freshness, import_run,
                  milliseconds, normalized)
from transport import Rejected, require


def open_project(area, create=False):
    db = db_open(area, create)
    if create:
        db.executescript((LAB / "project.sql").read_text())
        db.execute("INSERT OR IGNORE INTO project_schema VALUES(1,?)", (uuid4().hex,))
    try:
        row = db.execute("SELECT version FROM project_schema").fetchone()
        require(row and row[0] == 1, "versão de projeto incompatível")
    except (Rejected, sqlite3.Error):
        db.close()
        raise
    return db


def generation_state(db, generation, validation=None):
    row = db.execute("SELECT recipe,profile,unit FROM generation WHERE id=?", (generation,)).fetchone()
    config = json.loads(row["recipe"])
    require(digest(config) == row["profile"] and config["unit"] == row["unit"],
            "receita persistida incompatível")
    dependencies = [dict(path=r["file"], sha256=r["revision"], stamp=json.loads(r["stamp"]))
                    for r in db.execute("SELECT * FROM dependency WHERE generation=?", (generation,))]
    attempts = [dict(r) for r in db.execute("SELECT path,errno FROM missing WHERE generation=?",
                                            (generation,))]
    return freshness(config, dependencies, dict(attempts=attempts), validation)


def publish(db, job, project, view, members, context, configs, before_commit=None, builds=()):
    db.execute("BEGIN IMMEDIATE")
    head = db.execute("SELECT snapshot FROM project_head WHERE project=? AND view=?",
                      (project, view)).fetchone()
    require(not head or head[0] <= job, "snapshot ultrapassado")
    require(db.execute("SELECT max(id) FROM project_run WHERE project=? AND view=?",
                       (project, view)).fetchone()[0] == job, "atualização ultrapassada")
    validation = Validation()
    for unit, profile, generation, _ in members:
        if generation is not None:
            active = db.execute("SELECT generation FROM active WHERE unit=? AND profile=?",
                                (unit, profile)).fetchone()
            require(active and active[0] == generation, "geração substituída durante atualização")
            state, reason = generation_state(db, generation, validation)
            require(state == "atual", reason)
    seal = digest([members, context])
    if head:
        persisted = db.execute("SELECT seal FROM project_snapshot WHERE id=?", (head[0],)).fetchone()[0]
        if persisted == seal:
            db.commit()
            return head[0]
    db.execute("UPDATE project_run SET manifest=?,context=? WHERE id=?",
               (canonical(configs), canonical(context), job))
    db.execute("INSERT INTO project_snapshot VALUES(?,?)", (job, seal))
    db.executemany("INSERT INTO project_member VALUES(?,?,?,?,?)", ((job, *row) for row in members))
    db.execute("INSERT INTO project_head VALUES(?,?,?) ON CONFLICT(project,view) "
               "DO UPDATE SET snapshot=excluded.snapshot", (project, view, job))
    if before_commit:
        before_commit()
    validation = Validation()
    for _, _, generation, _ in members:
        if generation is not None:
            state, reason = generation_state(db, generation, validation)
            require(state == "atual", reason)
    for kind, payload, inputs in builds:
        store_build(db, job, kind, payload, inputs)
    db.commit()
    return job


def update(area, project, view, configs, context, failures, before_commit=None, before_publish=None, builds=()):
    start = perf_counter()
    members = [(unit, "unavailable", None, reason) for unit, reason in sorted(failures.items())]
    metrics = [dict(unit=unit, result="recusada", cause="receita", diagnostic=reason) for unit, reason in sorted(failures.items())]
    with closing(open_project(area, create=True)) as db:
        job = db.execute("INSERT INTO project_run(project,view,manifest,context) VALUES(?,?,'{}','{}')",
                         (project, view)).lastrowid
        validation = Validation()
        for unit, config in sorted(configs.items()):
            profile = digest(config)
            existing = db.execute("SELECT generation FROM active WHERE unit=? AND profile=?",
                                  (unit, profile)).fetchone()
            if existing and generation_state(db, existing[0], validation)[0] == "atual":
                members.append((unit, profile, existing[0], None))
                metrics.append(dict(unit=unit, result="reutilizada"))
                continue
            opened = None
            cause = "ambiente"
            try:
                opened = collect(area, config)
                cause = "compilador"
                require(opened["status"] == 0, opened["diagnostics"].strip() or "compilação inválida")
                cause = "observador"
                imported = import_run(area, opened["ticket"])
            except (Rejected, OSError, KeyError, ValueError, subprocess.SubprocessError) as exc:
                members.append((unit, profile, None, str(exc)))
                metrics.append(dict(unit=unit, result="recusada", cause=cause, diagnostic=str(exc)[:2000]))
                if opened:
                    shutil.rmtree(area / "runs" / str(opened["ticket"]), ignore_errors=True)
            else:
                members.append((unit, profile, imported["generation"], None))
                folder = area / "runs" / str(opened["ticket"])
                for artifact in folder.iterdir():
                    if artifact.name != "products":
                        artifact.unlink()
                for artifact in (folder / "products").iterdir():
                    if artifact.suffix != ".c":
                        artifact.unlink()
                metrics.append(dict(unit=unit, result="coletada", collect_ms=opened["collect_ms"],
                                    import_ms=imported["import_ms"], decode_ms=imported["decode_ms"],
                                    persist_ms=imported["persist_ms"], counts=imported["counts"],
                                    stream_bytes=opened["stream_bytes"]))
        if before_publish:
            before_publish()
        snapshot = publish(db, job, project, view, sorted(members), context, configs, before_commit, builds)
    return dict(project=project, view=view, snapshot=snapshot, units=metrics,
                counts=dict(Counter(row["result"] for row in metrics)), update_ms=milliseconds(start))


def token(namespace, generation, identity):
    return f"{namespace[:12]}:{generation}:{identity}"


CATALOG = """
FROM project_member m JOIN scope s ON s.generation=m.generation
WHERE m.snapshot=? AND s.category IN ('FUNCTION','PROCEDURE')
"""


def site(row):
    if row["file"]:
        return [row["file"], row["line"], row["column_number"], row["start"], row["end"]]
    return None


def catalog_row(row, namespace):
    return dict(id=token(namespace, row["generation"], f"s{row['identity']}"), name=row["name"],
                module=row["generation"], kind=row["category"],
                visibility=row["visibility"],
                site=site(row), origin="physical" if row["file"] else "incomplete")


def members_of(db, snapshot):
    return db.execute("SELECT * FROM project_member WHERE snapshot=? ORDER BY unit",
                      (snapshot,)).fetchall()


def snapshot_of(db, project, view, history):
    if history is not None:
        row = db.execute("SELECT r.id FROM project_run r JOIN project_snapshot s USING(id) "
                         "WHERE r.project=? AND r.view=? AND r.id=?", (project, view, history)).fetchone()
    else:
        row = db.execute("SELECT snapshot FROM project_head WHERE project=? AND view=?",
                         (project, view)).fetchone()
    return row[0] if row else None


def relation_filter(snapshot, namespace, action, name, unit, identity, kind=None, recipe=None):
    clauses = ["m.snapshot=?"]
    params = [snapshot]
    if name:
        clauses.append("o.name=?" if action == "outgoing" else "i.name=?")
        params.append(name)
    for column, value in (("m.unit", unit), ("i.kind", kind), ("m.profile", recipe)):
        if value is not None:
            clauses.append(f"{column}=?")
            params.append(value)
    if action == "outgoing" and identity:
        namespace_id, generation, owner = identity.split(":", 2)
        clauses.extend(("i.generation=?", "i.owner_id=?"))
        params.extend((generation, owner.removeprefix("s")))
        if namespace_id != namespace[:12] or not owner.startswith("s"):
            clauses.append("0")
    source = (" FROM project_member m JOIN invocation i ON i.generation=m.generation "
              "JOIN scope o ON o.generation=i.generation AND o.identity=i.owner_id WHERE ")
    return source + " AND ".join(clauses), params


def relation_rows(db, snapshot, namespace, action, name, unit, identity, details, build_context,
                  *, kind=None, recipe=None, page=None):
    source, params = relation_filter(snapshot, namespace, action, name, unit, identity, kind, recipe)
    sql = "SELECT i.*" + source + " ORDER BY m.unit,i.file,i.start"
    if page:
        sql += " LIMIT ? OFFSET ?"
        params.extend(page)
    invocations = db.execute(sql, params)
    by_name, provenance = {}, {}
    for row in invocations:
        g, symbol = row["generation"], row["symbol"]
        if row["name"] not in by_name and row["target"] is None and not row["deferred"] and not row["local_entry"]:
            functions = db.execute("SELECT s.generation,s.identity " + CATALOG +
                                   " AND s.visibility='public' AND s.name=? ORDER BY s.generation,s.identity",
                                   (snapshot, row["name"]))
            by_name[row["name"]] = [tuple(f) for f in functions]
        target = token(namespace, g, f"s{row['target']}") if row["target"] is not None else None
        choices = [token(namespace, gen, f"s{ident}") for gen, ident in by_name.get(row["name"], ()) if gen != g]
        if target:
            state, reason, choices = "local_compiler", None, []
        elif row["deferred"]:
            state, reason, choices = "runtime_dependent", "entrada C adiada pelo compilador", []
        elif row["local_entry"]:
            state, reason, choices = "local_native_entry", "entrada local emitida sem rotina Harbour associada", []
        elif not choices:
            state, reason = "external_unresolved", "nenhuma declaração pública candidata na visão"
        elif len(choices) == 1:
            state, reason = "external_candidate", "declaração pública compatível, sem prova de seleção"
        else:
            state, reason = "external_ambiguous", "múltiplas declarações públicas, sem prova de seleção"
        if action == "incoming" and identity and target != identity and identity not in choices:
            continue
        answer = dict(id=token(namespace, g, digest(site(row))[:20]), module=g, name=row["name"],
                      kind=row["kind"], site=site(row), owner=token(namespace, g, f"s{row['owner_id']}"),
                      state=state, target=target, candidates=choices, reason=reason)
        if action == "uses" and identity and answer["id"] != identity:
            continue
        if build_context and g == build_context["generation"]:
            payload = build_context["payload"]
            slot = payload["objects"][0]["selected_slots"].get(str(symbol))
            link = dict(state=build_context["state"], build=build_context["id"])
            if slot and link["state"] in ("atual", "histórico"):
                link.update(slot=slot["slot"], c_symbol=slot["c_symbol"])
                candidate_name = slot["c_symbol"]
                claim = payload["link"]["selected"].get(candidate_name) if slot["relocation"] else None
                link["selection"] = claim
                if embedded := payload["objects"][0]["embedded"].get(candidate_name):
                    link["object_destination"] = embedded
                link["candidates"] = [dict(source=c["source"], site=c["invocation"],
                                            archive=c["archive"], object=c["object"])
                                      for c in payload["candidates"] if c["symbol"]["name"] == candidate_name]
                link["archive_candidates"] = [c for c in payload.get("archive_candidates", ())
                                              if c["symbol"] == candidate_name]
                if details:
                    link["table_entry"] = slot
                    link["wrapper_internal"] = [c["calls"] for c in payload["candidates"]
                                                if claim and c["object_sha256"] == claim["object_sha256"]]
            else:
                link["reason"] = "evidência desatualizada ou símbolo sem slot comprovado neste contexto"
            answer["link"] = link
        selection = answer.get("link", {}).get("selection")
        embedded = answer.get("link", {}).get("object_destination")
        answer["conclusion"] = ("implementation_c_proven" if embedded or
                                (selection and selection.get("language") == "C") else
                                "linker_selected" if selection else state)
        if details:
            if g not in provenance:
                evidence = db.execute("SELECT provenance FROM generation WHERE id=?", (g,)).fetchone()
                provenance[g] = json.loads(evidence[0])["symbols"]
            answer["compiler"] = dict(id=token(namespace, g, symbol), **provenance[g][str(symbol)])
        else:
            answer.pop("reason")
            if not answer["candidates"]:
                answer.pop("candidates")
            if answer["target"] is None:
                answer.pop("target")
            if "link" in answer:
                link = answer["link"]
                if selection:
                    link["selection"] = {key: selection[key] for key in
                                         ("symbol", "language", "provider", "provider_source",
                                          "provider_line", "provider_generation", "provider_scope", "provider_debug", "provider_source_proof")
                                         if key in selection}
                candidates = link.pop("candidates", [])
                if candidates and not selection:
                    link["candidates"] = [dict(source=c["source"], line=c["site"]["line"]) for c in candidates]
        yield answer


def observation_rows(db, snapshot, namespace, action, name, unit, identity, details, members,
                     build_context, root, args=None):
    if action == "functions":
        for row in db.execute("SELECT s.* " + CATALOG +
                              " AND (? IS NULL OR s.name=?) AND (? IS NULL OR m.unit=?) "
                              "ORDER BY m.unit,s.name,s.identity", (snapshot, name, name, unit, unit)):
            item = catalog_row(row, namespace)
            if identity is None or item["id"] == identity:
                yield item
    elif action in ("uses", "outgoing", "incoming"):
        yield from relation_rows(db, snapshot, namespace, action, name, unit, identity, details, build_context)
    elif action == "impact":
        require(unit is not None, "impact requer --unit com caminho do documento")
        rows = db.execute("SELECT m.unit,m.generation,d.revision,'observed' AS reason "
                          "FROM project_member m JOIN dependency d ON d.generation=m.generation "
                          "WHERE m.snapshot=? AND d.file=? UNION "
                          "SELECT m.unit,m.generation,NULL,'search_candidate' FROM project_member m "
                          "JOIN missing d ON d.generation=m.generation WHERE m.snapshot=? AND d.path=? "
                          "ORDER BY 1", (snapshot, unit, snapshot, unit))
        yield from map(dict, rows)
        potential = db.execute(
            "SELECT DISTINCT c.unit,c.generation,s.name FROM project_member p "
            "JOIN scope s ON s.generation=p.generation "
            "JOIN project_member c ON c.snapshot=p.snapshot AND c.unit<>p.unit "
            "JOIN invocation i ON i.generation=c.generation AND i.name=s.name AND i.target IS NULL "
            "WHERE p.snapshot=? AND p.unit=? AND s.visibility='public' ORDER BY c.unit,s.name",
            (snapshot, unit))
        for affected in potential:
            yield dict(affected, reason="public_symbol_candidate")
        for build in db.execute("SELECT id,inputs FROM build_evidence WHERE snapshot=? ORDER BY id", (snapshot,)):
            if unit in json.loads(build["inputs"]):
                yield dict(build=build["id"], file=unit, reason="build_input")
    elif action == "packages":
        seen = set()
        for build in db.execute("SELECT payload FROM build_evidence WHERE snapshot=? AND kind='make' ORDER BY id",
                                (snapshot,)):
            payload = json.loads(build["payload"])
            if payload["origin"] != "hbmk2_planned" or payload["status"] != 0:
                continue
            for path in payload.get("processed_packages", []):
                if path in seen or (name and name not in (Path(path).stem.upper(), Path(path).name.upper())):
                    continue
                seen.add(path)
                record = payload["files"][path]
                yield dict(file=path, revision=record["sha256"], conclusion="hbmk2_configuration",
                           **(dict(content=record["content"]) if details else {}))
    elif action == "builds":
        for build in db.execute("SELECT * FROM build_evidence WHERE snapshot=? ORDER BY id", (snapshot,)):
            if identity and identity != build["id"]:
                continue
            inputs = json.loads(build["inputs"])
            changed = changed_inputs(inputs)
            payload = json.loads(build["payload"])
            kind = "hbmk2" if payload["origin"] == "hbmk2_planned" else build["kind"]
            answer = dict(id=build["id"], kind=kind, module=build["generation"],
                          origin=payload["origin"], inputs=len(inputs), changed=changed)
            if details:
                answer.update(payload=payload, fingerprints=inputs)
            yield answer
    else:
        project_classes = None
        if action == "messages" and args.project_candidates:
            project_classes = []
            for row in db.execute("SELECT g.id,g.provenance FROM project_member m JOIN generation g"
                                  " ON g.id=m.generation WHERE m.snapshot=? ORDER BY m.unit", (snapshot,)):
                project_classes.extend(class_rows(db, json.loads(row["provenance"]), row["id"],
                                                  namespace, None, None, False))
        for member in members:
            g = member["generation"]
            if g is None or (unit and member["unit"] != unit):
                continue
            value = db.execute("SELECT provenance FROM generation WHERE id=?", (g,)).fetchone()[0]
            data = json.loads(value)
            if action == "classes":
                yield from class_rows(db, data, g, namespace, name, identity, details)
            elif action == "messages":
                yield from message_rows(db, data, g, namespace, name, identity,
                                        args.candidate_offset, args.candidate_limit, project_classes)
            elif action == "evidence":
                yield dict(module=g, **(data if details else
                           {key: data[key] for key in ("counts", "config", "emissions", "gaps")}))


def class_rows(db, data, generation, namespace, name, identity, details):
    from queries import graph_nodes, rule_index

    graph = data["origin_graph"]
    rules, expansions = rule_index(data.get("rule_timeline", []))
    scopes = {row["identity"]: row for row in db.execute(
        "SELECT * FROM scope WHERE generation=?", (generation,))}
    records = []
    classes = {}
    manual_owners = {event["owner"] for event in data["messages"]
                     if event["name"] == "NEW" and event["argument"] and
                     (event.get("receiver") or {}).get("name") == "HBCLASS"}
    bases = {}
    indirect_scopes = {row["target"]: row["origin"] for row in data.get("incomplete_origins", [])
                       if row["kind"] == "escopo"}
    for ordinal, event in enumerate(data["messages"]):
        selector = event["name"]
        if selector not in ("NEW", "ADDMETHOD", "ADDCLSMETHOD", "ADDINLINE", "ADDMULTIDATA", "ADDMULTICLSDATA",
                            "ADDDELEGATE", "ADDVIRTUAL", "ADDDATA", "ADDCLASSDATA"):
            continue
        applied = []
        for _, node in graph_nodes(graph, event["origin"]):
            expansion = expansions.get(node.get("expansion"))
            rule = rules.get(expansion["rule"]) if expansion else None
            rule_site = rule and graph.get(str(rule["origin"]))
            if rule_site and Path(rule_site["file"]).name == "hbclass.ch":
                applied.append((expansion, rule_site))
        owner = event["owner"]
        if not applied and owner not in manual_owners:
            continue
        if not applied and selector == "NEW" and (event.get("receiver") or {}).get("name") != "HBCLASS":
            continue
        operands = event.get("operands", [])
        if selector == "NEW" and event["argument"]:
            classes.setdefault(owner, set()).add(event["argument"])
            bases[owner] = [item for item in operands if item["role"] == "base-reference"]
        records.append((ordinal, event, applied))

    for ordinal, event, applied in records:
        owner = event["owner"]
        class_names = sorted(classes.get(owner, ()))
        cls = class_names[0] if len(class_names) == 1 else None
        ref = event["reference"]
        target = ref["target"] if ref else None
        data_names = [item["name"] for item in event.get("operands", []) if item["role"] == "data-name"]
        label = event["argument"] if event["name"] not in ("ADDMULTIDATA", "ADDMULTICLSDATA") else None
        member = token(namespace, generation, f"m{ordinal}")
        implementation = token(namespace, generation, f"s{target}") if target else None
        constructor = token(namespace, generation, f"s{owner}")
        if identity and identity not in (member, implementation, constructor):
            continue
        if name and name not in {v.upper() for v in (label, cls, *data_names) if v}:
            continue
        sites = [graph.get(str(expansion["origin"])) for expansion, _ in applied if expansion["origin"]]
        sites = [point for point in sites if point and point["kind"] == "physical"]
        impl_origin = indirect_scopes.get(target)
        declaration = sites[-1] if sites else event["site"]
        implementation_triggers = [node for _, node in graph_nodes(graph, impl_origin)
                                   if node["kind"] == "physical" and node["file"] == declaration["file"] and
                                   node["line"] != declaration["line"] and
                                   bytes.fromhex(node["bytes"]).upper() in (b"METHOD", b"ACCESS", b"ASSIGN")
                                   ] if declaration else []
        trigger = implementation_triggers[0] if len(implementation_triggers) == 1 else None
        answer = dict(id=member, kind="class_construction_candidate" if event["name"] == "NEW"
                      else "method_registration_code" if event["name"] == "ADDMETHOD"
                      else "member_installation_code", name=label, argument=label, class_name=cls,
                      class_association="same_compiler_owner" if cls else None, owner=constructor,
                      module=generation, installation=event["name"], implementation=implementation,
                      implementation_site=site(scopes[target]) if target in scopes else None,
                      implementation_origin=impl_origin, implementation_trigger=trigger,
                      implementation_line=trigger["line"] if trigger else None,
                      constructor_name=scopes[owner]["name"] if owner in scopes else None,
                      bases=bases.get(owner, []), data_names=data_names,
                      scope_flags=event.get("scope_flags"),
                      declaration_site=declaration, evidence="pp_rule" if applied else "compiler_receiver_candidate",
                      dynamic_target=None, origin=event["origin"])
        if details:
            answer.update(selector=event, expansions=[
                dict(expansion=expansion["expansion"], trigger=graph.get(str(expansion["origin"])), rule_site=rule_site)
                for expansion, rule_site in applied])
        if details and impl_origin:
            # PP joins have two spelling operands. For substitutions the
            # second input is the trigger, never a spelling operand.
            todo, fragments, steps = [impl_origin], [], []
            while todo:
                node_id = todo.pop()
                node = graph.get(str(node_id))
                if not node:
                    fragments.append(None)
                elif node["kind"] == "physical":
                    fragments.append(dict(node, node=node_id))
                else:
                    left, right = node["inputs"]
                    if node["kind"] == "join":
                        todo.append(right)
                    todo.append(left)
            for node_id, node in graph_nodes(graph, impl_origin):
                expansion = expansions.get(node.get("expansion"))
                if expansion:
                    rule = rules[expansion["rule"]]
                    steps.append(dict(node=node_id, expansion=expansion, rule=rule,
                                      rule_site=graph.get(str(rule["origin"])),
                                      trigger=graph.get(str(expansion["origin"]))))
            answer.update(spelling_fragments=fragments, implementation_steps=steps,
                          compiled_name=scopes[target]["name"] if target in scopes else None)
        yield answer


def message_rows(db, data, generation, namespace, name, identity, offset=0, limit=25,
                 project_classes=None):
    matches = [(ordinal, event) for ordinal, event in enumerate(data["messages"])
               if (not name or event["name"] == name) and
               (not identity or identity == token(namespace, generation, f"m{ordinal}"))]
    if not matches:
        return
    constructors = {}
    members = {}
    classes = (class_rows(db, data, generation, namespace, None, None, False)
               if project_classes is None else project_classes)
    for row in classes:
        if row["kind"] == "class_construction_candidate" and row["constructor_name"]:
            constructors.setdefault(row["constructor_name"], []).append(row)
        elif row["name"]:
            members.setdefault(row["name"].upper(), []).append(row)
        else:
            for label in dict.fromkeys(row["data_names"]):
                members.setdefault(label.upper(), []).append(row)

    for ordinal, event in matches:
        receiver = event.get("receiver") or {}
        roots = constructors.get(receiver.get("name"), ())
        paths, pending = {}, [(root, ()) for root in roots]
        # Bound the graph walk in the presence of diamonds and malformed cycles.
        steps = 0
        while pending and steps < 100:
            row, prefix = pending.pop()
            owner = row["owner"]
            if any(edge["owner"] == owner for edge in prefix):
                continue
            path = [*prefix, dict(owner=owner, name=row["constructor_name"], origin=row["origin"],
                                  module=row["module"])]
            paths.setdefault(owner, []).append(path)
            for edge in reversed(row["bases"]):
                for base in constructors.get(edge["name"], ()):
                    pending.append((base, path[:-1] + [dict(path[-1], base=edge)]))
            steps += 1
        candidates = members.get(event["name"], ())
        details = [dict(id=row["id"], implementation=row["implementation"],
                        class_name=row["class_name"], paths=paths.get(row["owner"], []),
                        reason=("compiler_constructor_reference_path" if project_classes is None else
                                "snapshot_constructor_reference_candidate") if row["owner"] in paths else
                               "selector_observed_in_same_unit" if row["module"] == generation else
                               "selector_observed_in_snapshot")
                   for row in candidates[offset:offset + limit]]
        yield dict(id=token(namespace, generation, f"m{ordinal}"), module=generation,
                   **(event | dict(owner=token(namespace, generation, f"s{event['owner']}"))),
                   member_candidates=details, candidates_observed=len(candidates),
                   candidate_offset=offset,
                   next_candidate_offset=offset + limit if offset + limit < len(candidates) else None,
                   candidates_incomplete=len(details) != len(candidates),
                   candidate_scope="unit" if project_classes is None else "snapshot",
                   paths_truncated=bool(pending),
                   reason="seletor compilado; despacho indeterminado")


def changed_inputs(inputs):
    changed = []
    for path, old in inputs.items():
        try:
            current = sha(Path(path).read_bytes())
        except OSError:
            current = None
        if current != old:
            changed.append(path)
    return changed


def store_build(db, snapshot, kind, payload, inputs, generation=None):
    if generation is not None:
        require(db.execute("SELECT 1 FROM project_member WHERE snapshot=? AND generation=?",
                           (snapshot, generation)).fetchone(), "geração fora do snapshot")
        state, reason = generation_state(db, generation)
        require(state == "atual", reason)
    require(not changed_inputs(inputs), "entradas de build alteradas")
    identity = digest([snapshot, kind, generation, payload, inputs])
    db.execute("INSERT OR IGNORE INTO build_evidence VALUES(?,?,?,?,?,?)",
               (identity, snapshot, generation, kind, canonical(payload), canonical(inputs)))
    return identity


def add_build(area, snapshot, kind, payload, inputs, generation=None):
    with closing(open_project(area)) as db:
        db.execute("BEGIN IMMEDIATE")
        identity = store_build(db, snapshot, kind, payload, inputs, generation)
        db.commit()
    return identity
