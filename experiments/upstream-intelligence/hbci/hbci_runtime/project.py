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


def publish(db, job, project, view, members, context, before_commit=None, builds=()):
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
        job = db.execute("INSERT INTO project_run(project,view,manifest,context) VALUES(?,?,?,?)",
                         (project, view, canonical(configs), canonical(context))).lastrowid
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
        snapshot = publish(db, job, project, view, sorted(members), context, before_commit, builds)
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
                                          "provider_line", "provider_generation", "provider_scope")
                                         if key in selection}
                candidates = link.pop("candidates", [])
                if candidates and not selection:
                    link["candidates"] = [dict(source=c["source"], line=c["site"]["line"]) for c in candidates]
        yield answer


def observation_rows(db, snapshot, namespace, action, name, unit, identity, details, members,
                     build_context, root):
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
        for member in members:
            g = member["generation"]
            if g is None or (unit and member["unit"] != unit):
                continue
            value = db.execute("SELECT provenance FROM generation WHERE id=?", (g,)).fetchone()[0]
            data = json.loads(value)
            if action == "classes":
                yield from class_rows(data, g, namespace, name, details, root)
            elif action == "messages":
                for ordinal, event in enumerate(data["messages"]):
                    if not name or event["name"] == name:
                        yield dict(id=token(namespace, g, f"m{ordinal}"), module=g,
                                   **(event | dict(owner=token(namespace, g, f"s{event['owner']}"))),
                                   reason="seletor compilado; receptor e despacho em execução indeterminados")
            elif action == "evidence":
                yield dict(module=g, **(data if details else
                           {key: data[key] for key in ("counts", "config", "emissions", "gaps")}))


def class_rows(data, generation, namespace, name, details, root):
    graph = data["origin_graph"]
    for event in data["messages"]:
        if event["name"] not in ("NEW", "ADDMETHOD") or not event["argument"] or not event["origin"]:
            continue
        frontier, seen, source = [str(event["origin"])], set(), []
        while frontier:
            key = frontier.pop()
            if key in seen:
                continue
            seen.add(key)
            node = graph[key]
            if node["kind"] == "physical":
                source.append(node)
            else:
                frontier.extend(str(x) for x in node["inputs"] if x)
        if not any(Path(n["file"]).resolve() == root / "include/hbclass.ch" for n in source):
            continue
        if name and event["argument"].upper() != name:
            continue
        ref = event["reference"]
        target = ref["target"] if ref else None
        answer = dict(kind="class_construction_candidate" if event["name"] == "NEW" else
                           "method_registration_code", argument=event["argument"],
                      owner=token(namespace, generation, f"s{event['owner']}"), module=generation,
                      implementation=token(namespace, generation, f"s{target}") if target is not None else None,
                      class_association=None, dynamic_target=None, origin=event["origin"])
        if details:
            answer.update(fragments=source, selector=event, provenance="PP e argumentos nativos do envio")
        yield answer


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
