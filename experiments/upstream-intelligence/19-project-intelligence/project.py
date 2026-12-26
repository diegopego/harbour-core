"""Project views over validated, independently reusable Harbour generations."""
import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from time import perf_counter
from uuid import uuid4

from build import LAB, ROOT, sha
from live import (canonical, collect, db_open, digest, freshness, import_run,
                  milliseconds, normalized, recipe)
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


def generation_state(db, generation):
    row = db.execute("SELECT * FROM generation WHERE id=?", (generation,)).fetchone()
    config = json.loads(row["recipe"])
    require(digest(config) == row["profile"] and config["unit"] == row["unit"],
            "receita persistida incompatível")
    dependencies = [dict(path=r["file"], sha256=r["revision"], stamp=json.loads(r["stamp"]))
                    for r in db.execute("SELECT * FROM dependency WHERE generation=?", (generation,))]
    attempts = [dict(r) for r in db.execute("SELECT path,errno FROM missing WHERE generation=?",
                                            (generation,))]
    return freshness(config, dependencies, dict(attempts=attempts))


def absolute(root, path):
    return normalized(root / path)


def load_manifest(area, path):
    raw = json.loads(path.read_text())
    require(isinstance(raw, dict) and set(raw) <= {"project", "view", "defaults", "units"},
            "manifesto de projeto inválido")
    project, view = raw["project"], raw["view"]
    require(all(isinstance(name, str) and name.strip() for name in (project, view)),
            "nome de projeto ou visão vazio")
    configs = {}
    root = path.parent.resolve()
    for entry in raw["units"]:
        entry = {"path": entry} if isinstance(entry, str) else entry
        options = raw.get("defaults", {}) | entry
        require(set(options) <= {"path", "includes", "defines", "mode", "capture"}, "opções de perfil desconhecidas")
        unit = absolute(root, options["path"])
        require(unit not in configs, "unidade duplicada na mesma visão")
        configs[unit] = recipe(area, unit, [absolute(root, p) for p in options.get("includes", [])],
                               options.get("defines", []), options.get("mode", 3))
        if "capture" in options:
            require(not ({"includes", "defines", "mode"} & options.keys()),
                    "perfil capturado deve herdar as opções do Make")
            configs[unit] = replay_recipe(area, unit, configs[unit], options["capture"])
    return project, view, configs


def replay_recipe(area, unit, config, build_id):
    with closing(open_project(area)) as db:
        row = db.execute("SELECT payload FROM build_evidence WHERE id=? AND kind='make'", (build_id,)).fetchone()
    require(row, "build do Make desconhecido")
    capture = json.loads(row[0])
    candidates = [r for r in capture["invocations"] if len(r["argv"]) >= 3 and
                  Path(r["argv"][0]).name == "harbour" and normalized(r["argv"][1]) == unit]
    require(len(candidates) == 1, "invocação Harbour ausente ou ambígua")
    invocation = candidates[0]
    options = invocation["argv"][2:]
    modes = [opt for opt in options if opt in ("-gc0", "-gc3")]
    includes = [normalized(opt[2:]) for opt in options if opt.startswith("-i") and opt != "-i-"]
    require(not invocation["response_files"] and invocation["status"] == 0 and len(modes) == 1 and
            all(opt in ("-n1", "-q0", "-w3", "-es2", "-kmo", "-i-", "-l", *modes) or
                (opt.startswith("-i/") and not opt.startswith("-i//")) for opt in options),
            "opções do Make fora do recorte de replay")
    return config | dict(origin="receita_experimental_reproduzida", captured_build=build_id,
                         cwd=invocation["cwd"], captured_options=options, includes=includes,
                         mode=int(modes[0][-1]), defines=[], effective_config=[0, 1, 0],
                         environment=dict(config["environment"], SOURCE_DATE_EPOCH=capture["environment"]["SOURCE_DATE_EPOCH"]))


def publish(db, job, project, view, members, before_commit=None):
    db.execute("BEGIN IMMEDIATE")
    head = db.execute("SELECT snapshot FROM project_head WHERE project=? AND view=?",
                      (project, view)).fetchone()
    require(not head or head[0] <= job, "snapshot ultrapassado")
    require(db.execute("SELECT max(id) FROM project_run WHERE project=? AND view=?",
                       (project, view)).fetchone()[0] == job, "atualização ultrapassada")
    for unit, profile, generation, _ in members:
        if generation is not None:
            active = db.execute("SELECT generation FROM active WHERE unit=? AND profile=?",
                                (unit, profile)).fetchone()
            require(active and active[0] == generation, "geração substituída durante atualização")
            state, reason = generation_state(db, generation)
            require(state == "atual", reason)
    seal = digest(members)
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
    for _, _, generation, _ in members:
        if generation is not None:
            state, reason = generation_state(db, generation)
            require(state == "atual", reason)
    db.commit()
    return job


def update(area, manifest, before_commit=None):
    start = perf_counter()
    project, view, configs = load_manifest(area, manifest)
    members, metrics = [], []
    with closing(open_project(area, create=True)) as db:
        job = db.execute("INSERT INTO project_run(project,view,manifest) VALUES(?,?,?)",
                         (project, view, canonical(configs))).lastrowid
        for unit, config in sorted(configs.items()):
            profile = digest(config)
            existing = db.execute("SELECT generation FROM active WHERE unit=? AND profile=?",
                                  (unit, profile)).fetchone()
            if existing and generation_state(db, existing[0])[0] == "atual":
                members.append((unit, profile, existing[0], None))
                metrics.append(dict(unit=unit, result="reutilizada"))
                continue
            try:
                opened = collect(area, config)
                require(opened["status"] == 0, opened["diagnostics"].strip() or "compilação inválida")
                imported = import_run(area, opened["ticket"])
            except (Rejected, OSError, KeyError, ValueError, subprocess.SubprocessError) as exc:
                members.append((unit, profile, None, str(exc)))
                metrics.append(dict(unit=unit, result="recusada", diagnostic=str(exc)))
            else:
                members.append((unit, profile, imported["generation"], None))
                metrics.append(dict(unit=unit, result="coletada", collect_ms=opened["collect_ms"],
                                    import_ms=imported["import_ms"], counts=imported["counts"],
                                    stream_bytes=opened["stream_bytes"]))
        snapshot = publish(db, job, project, view, members, before_commit)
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
    return dict(id=token(namespace, row["generation"], row["identity"]), name=row["name"],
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


def relation_rows(db, snapshot, namespace, action, name, unit, identity, details, build_context):
    functions = db.execute("SELECT s.* " + CATALOG + " ORDER BY s.generation,s.identity", (snapshot,))
    by_name = {}
    for function in functions:
        if function["visibility"] == "public":
            by_name.setdefault(function["name"], []).append((function["generation"], function["identity"]))
    invocations = db.execute(
        "SELECT i.*,o.name AS owner_name FROM project_member m JOIN invocation i ON i.generation=m.generation "
        "JOIN scope o ON o.generation=i.generation AND o.identity=i.owner_id "
        "WHERE m.snapshot=? AND (? IS NULL OR m.unit=?) ORDER BY m.unit,i.file,i.start",
        (snapshot, unit, unit))
    provenance = {}
    for row in invocations:
        g, symbol = row["generation"], row["symbol"]
        if action == "outgoing" and (name and row["owner_name"] != name or
                                     identity and token(namespace, g, row["owner_id"]) != identity):
            continue
        if action != "outgoing" and name and row["name"] != name:
            continue
        if g not in provenance:
            evidence = db.execute("SELECT provenance FROM generation WHERE id=?", (g,)).fetchone()
            provenance[g] = json.loads(evidence[0])["symbols"]
        native = provenance[g][str(symbol)]
        target = token(namespace, g, row["target"]) if row["target"] is not None else None
        choices = [token(namespace, gen, ident) for gen, ident in by_name.get(row["name"], ()) if gen != g]
        if target:
            state, reason, choices = "local_compiler", None, []
        elif native.get("deferred"):
            state, reason = "runtime_dependent", "entrada C adiada pelo compilador"
        elif native.get("local"):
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
                      kind=row["kind"], site=site(row), owner=token(namespace, g, row["owner_id"]),
                      state=state, target=target, candidates=choices, reason=reason)
        if action == "uses" and identity and answer["id"] != identity:
            continue
        if build_context and g == build_context["generation"]:
            payload = build_context["payload"]
            slot = payload["objects"][0]["selected_slots"].get(str(symbol))
            link = dict(state=build_context["state"], build=build_context["id"])
            if slot and link["state"] != "desatualizado":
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
        if details:
            answer["compiler"] = dict(id=token(namespace, g, symbol), **native)
        yield answer


def observation_rows(db, snapshot, namespace, action, name, unit, identity, details, members,
                     build_context):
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
    elif action == "builds":
        for build in db.execute("SELECT * FROM build_evidence WHERE snapshot=? ORDER BY id", (snapshot,)):
            if identity and identity != build["id"]:
                continue
            inputs = json.loads(build["inputs"])
            changed = changed_inputs(inputs)
            payload = json.loads(build["payload"])
            answer = dict(id=build["id"], kind=build["kind"], module=build["generation"],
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
                yield from class_rows(data, g, namespace, name, details)
            elif action == "messages":
                for ordinal, event in enumerate(data["messages"]):
                    if not name or event["name"] == name:
                        yield dict(id=token(namespace, g, f"m{ordinal}"), module=g,
                                   **(event | dict(owner=token(namespace, g, event["owner"]))),
                                   reason="seletor compilado; receptor e despacho em execução indeterminados")
            elif action == "evidence":
                yield dict(module=g, **(data if details else
                           {key: data[key] for key in ("counts", "config", "emissions", "gaps")}))


def class_rows(data, generation, namespace, name, details):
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
        if not any(Path(n["file"]).resolve() == ROOT / "include/hbclass.ch" for n in source):
            continue
        if name and event["argument"].upper() != name:
            continue
        ref = event["reference"]
        target = ref["target"] if ref else None
        answer = dict(kind="class_construction_candidate" if event["name"] == "NEW" else
                           "method_registration_code", argument=event["argument"],
                      owner=token(namespace, generation, event["owner"]), module=generation,
                      implementation=token(namespace, generation, target) if target is not None else None,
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


def add_build(area, snapshot, kind, payload, inputs, generation=None):
    with closing(open_project(area)) as db:
        db.execute("BEGIN IMMEDIATE")
        if generation is not None:
            require(db.execute("SELECT 1 FROM project_member WHERE snapshot=? AND generation=?",
                               (snapshot, generation)).fetchone(), "geração fora do snapshot")
            state, reason = generation_state(db, generation)
            require(state == "atual", reason)
        require(not changed_inputs(inputs), "entradas de build alteradas")
        identity = digest([snapshot, kind, generation, payload, inputs])
        db.execute("INSERT OR IGNORE INTO build_evidence VALUES(?,?,?,?,?,?)",
                   (identity, snapshot, generation, kind, canonical(payload), canonical(inputs)))
        db.commit()
    return identity


def query(area, project, view, action, *, history=None, name=None, unit=None, identity=None,
          details=False, limit=25, offset=0, expect_snapshot=None, build=None):
    started = perf_counter()
    require(1 <= limit <= 100 and offset >= 0, "paginação fora do recorte")
    name = name.upper() if name else None
    unit = normalized(unit) if unit else None
    with closing(open_project(area)) as db:
        db.execute("BEGIN")
        snapshot = snapshot_of(db, project, view, history)
        answer = dict(project=project, view=view, snapshot=snapshot, coverage="parcial", limit=limit,
                      offset=offset, observed=0, returned=0, next_offset=None, rows=[])
        if snapshot is None:
            return dict(answer, state="desconhecido", reason="visão sem snapshot")
        require(expect_snapshot is None or expect_snapshot == snapshot, "snapshot mudou entre páginas")
        namespace = db.execute("SELECT namespace FROM project_schema").fetchone()[0]
        members = members_of(db, snapshot)
        diagnostics, modules = [], {}
        for m in members:
            g = m["generation"]
            if g is None:
                diagnostics.append(dict(unit=m["unit"], state="recusada", reason=m["diagnostic"]))
                continue
            if history is None:
                state, reason = generation_state(db, g)
                if state != "atual":
                    diagnostics.append(dict(unit=m["unit"], state=state, reason=reason))
            modules[g] = dict(unit=m["unit"], profile=m["profile"])
        stale = any(d["state"] != "recusada" for d in diagnostics)
        answer.update(state="histórico" if history is not None else "desatualizado" if stale else "atual",
                      units=len(members), accepted=len(modules), diagnostics=diagnostics)
        build_context = None
        if build:
            record = db.execute("SELECT * FROM build_evidence WHERE id=? AND snapshot=? AND kind='native'",
                                (build, snapshot)).fetchone()
            require(record is not None, "link ausente na visão selecionada")
            build_context = dict(record)
            build_context["payload"] = json.loads(record["payload"])
            build_context["state"] = ("histórico" if history is not None else
                                      "desatualizado" if changed_inputs(json.loads(record["inputs"])) else "atual")
        if not stale or action in ("impact", "status", "builds"):
            if action == "status":
                rows = iter(dict(module=g, **m) for g, m in modules.items())
            else:
                rows = observation_rows(db, snapshot, namespace, action, name, unit, identity,
                                        details, members, build_context)
            page, count = [], 0
            for count, row in enumerate(rows, 1):
                if offset < count <= offset + limit:
                    page.append(row)
            used = {row.get("module") for row in page}
            for row in page:
                for opaque in row.get("candidates", []):
                    used.add(int(opaque.split(":", 2)[1]))
            answer.update(observed=count, returned=len(page), rows=page,
                          next_offset=offset + limit if count > offset + limit else None,
                          modules={g: modules[g] for g in sorted(used & modules.keys())})
        answer["query_ms"] = milliseconds(started)
        return answer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area", type=Path)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("prepare")
    capture_command = commands.add_parser("capture")
    capture_command.add_argument("snapshot", type=int)
    capture_command.add_argument("targets", nargs="+")
    link_command = commands.add_parser("link")
    link_command.add_argument("snapshot", type=int)
    link_command.add_argument("source", type=Path)
    link_command.add_argument("--archive", action="append", nargs="+", default=[])
    link_command.add_argument("--harbour", action="append", default=[])
    link_command.add_argument("--reverse", action="store_true")
    index = commands.add_parser("update")
    index.add_argument("manifest", type=Path)
    for name in ("status", "functions", "uses", "incoming", "outgoing", "impact", "evidence",
                 "messages", "classes", "builds"):
        command = commands.add_parser(name)
        command.add_argument("project")
        command.add_argument("view")
        command.add_argument("--history", type=int)
        command.add_argument("--expect-snapshot", type=int)
        command.add_argument("--name")
        command.add_argument("--unit")
        command.add_argument("--id", dest="identity")
        command.add_argument("--limit", type=int, default=25)
        command.add_argument("--offset", type=int, default=0)
        command.add_argument("--details", action="store_true")
        command.add_argument("--build")
    args = vars(parser.parse_args())
    area, action = args.pop("area").resolve(), args.pop("action")
    try:
        require(area.is_relative_to(Path("/tmp")) and area.stat().st_mode & 0o077 == 0,
                "use área privada criada com mktemp em /tmp")
        if action == "prepare":
            from build import build
            result = build(area / "build")
        elif action == "capture":
            from capture import capture
            folder = area / ("make-" + uuid4().hex)
            tool = area / "build/reference/harbour"
            payload = capture(folder, args["targets"], tool)
            from native import dependencies
            paths = {tool, *map(Path, payload["config_files"])}
            for row in payload["invocations"]:
                paths.add(Path(row["argv"][0]))
                paths.update(Path(arg) for arg in row["argv"] if arg.endswith(".prg"))
            for dep in folder.glob("*.d"):
                paths.update(folder / d for d in dependencies(dep))
            paths.update(folder / name for name in payload["products"])
            inputs = {str(path.resolve()): sha(path.read_bytes()) for path in paths}
            result = dict(id=add_build(area, args["snapshot"], "make", payload, inputs),
                          origin=payload["origin"], invocations=len(payload["invocations"]))
        elif action == "link":
            from bridge import investigate
            identity, payload = investigate(area, args["snapshot"], args["source"],
                                            args["archive"], args["harbour"], args["reverse"])
            result = dict(id=identity, status=payload["link"]["status"],
                          selected=payload["link"]["selected"], alternate=payload.get("alternate"))
        elif action == "update":
            result = update(area, **args)
        else:
            result = query(area, action=action, **args)
    except (Rejected, OSError, ValueError, TypeError, KeyError, sqlite3.Error,
            subprocess.SubprocessError) as exc:
        print(canonical(dict(state="inválido", reason=str(exc))))
        return 2
    print(canonical(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
