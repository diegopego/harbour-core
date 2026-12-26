"""CLI de compilação observada, publicação e consulta de uma unidade."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import platform
import re
import sqlite3
import stat
import subprocess
import sys
from time import perf_counter
from uuid import uuid4

from build import ENV, LAB, build, sha
from transport import Rejected, decode, require

COVERAGE = "parcial: parâmetros formais e R/W diretos em funções"
FIXED_DEFINES = ['__DATE__="2000-01-01"', '__TIME__="00:00:00"',
                 "__TIMESTAMP__=t\"2000-01-01 00:00:00.000\""]
HOST = [platform.system(), platform.machine()]


def canonical(data):
    return json.dumps(data, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def digest(data):
    return sha(canonical(data).encode())


def milliseconds(start):
    return round((perf_counter() - start) * 1000, 3)


def db_open(area, create=False):
    path = area / "index.sqlite"
    db = sqlite3.connect(f"{path.as_uri()}?mode={'rwc' if create else 'rw'}", uri=True,
                         isolation_level=None, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if create and version == 0:
        db.executescript((LAB / "schema.sql").read_text())
        version = 17
    if version != 17:
        db.close()
        raise Rejected("versão de banco incompatível")
    return db


def normalized(path):
    return os.path.abspath(os.fspath(path))


def recipe(area, source, includes, defines, mode):
    source = normalized(source)
    directories = [normalized(entry) for entry in includes]
    require(Path(source).suffix.lower() == ".prg", "esperado um único arquivo PRG")
    require(all(re.fullmatch(r"[A-Za-z0-9/_.+-]+", item) for item in [str(area), source, *directories]),
            "caminho fora do alfabeto suportado nesta receita")
    names = [item.split("=", 1)[0] for item in defines]
    require(all(re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]*(?:=[a-zA-Z_0-9]+)?", item)
                for item in defines) and len(set(names)) == len(names) and
            not set(names) & {item.split("=")[0] for item in FIXED_DEFINES}, "defines fora do recorte")
    require(mode in (0, 3), "modalidade fora do recorte")
    build_data = json.loads((area / "build/build.json").read_text())
    compiler = build_data["binaries"]["observed"]
    return dict(unit=source, cwd=str(area), includes=directories, defines=[*defines, *FIXED_DEFINES],
                mode=mode, environment=ENV, host=HOST, compiler=compiler,
                observer=build_data["instrument_sha256"], standard_sha256=build_data["standard_sha256"],
                origin="invocação direta", builtin="padrão embutido", argv_response_files=[])


def command(config, binary, products):
    # Output routing is invocation-specific. Search paths and defines retain user order.
    destination = str(products) + os.sep
    return [str(binary), config["unit"], "-m", "-n", "-q0", f"-gc{config['mode']}",
            *("-i" + name for name in config["includes"]),
            *("-d" + value for value in config["defines"]),
            "-o" + destination, "-p" + destination, "-p+"]


def invoke(config, binary, products, run=None, events=None):
    products.mkdir()
    env = dict(config["environment"])
    if run:
        env.update(UP17_EVENTS=str(events), UP17_RUN=run)
    argv = command(config, binary, products)
    started = perf_counter()
    process = subprocess.run(argv, cwd=config["cwd"], env=env, capture_output=True, timeout=60)
    elapsed = milliseconds(started)
    artifacts = {path.name: path.read_bytes() for path in sorted(products.iterdir())}
    return process, artifacts, argv, elapsed


def collect(area, config, sink=None):
    require(HOST == config["host"] and sha(Path(config["compiler"]["path"]).read_bytes()) ==
            config["compiler"]["sha256"], "executável ou plataforma alterada")
    profile = digest(config)
    run = uuid4().hex
    with closing(db_open(area, create=True)) as db:
        ticket = db.execute("INSERT INTO ticket(run,unit,profile) VALUES(?,?,?)",
                            (run, config["unit"], profile)).lastrowid

    folder = area / "runs" / str(ticket)
    folder.mkdir(parents=True)
    events = folder / "events.tsv"
    result, products, argv, elapsed = invoke(config, config["compiler"]["path"], folder / "products",
                                             run, sink or events)
    for name, data in (("stdout", result.stdout), ("stderr", result.stderr)):
        (folder / name).write_bytes(data)
    raw = events.read_bytes() if events.is_file() else b""
    manifest = dict(run=run, ticket=ticket, profile=profile, recipe=config, argv=argv,
                    status=result.returncode, observer_status="pendente" if raw else "sem fluxo",
                    diagnostics={name: sha(data) for name, data in
                                 (("stdout", result.stdout), ("stderr", result.stderr))},
                    products={name: dict(sha256=sha(data), bytes=len(data)) for name, data in products.items()},
                    stream=dict(sha256=sha(raw), bytes=len(raw)), collect_ms=elapsed)
    (folder / "manifest.json").write_text(canonical(manifest) + "\n")
    return dict(ticket=ticket, profile=profile, status=result.returncode, collect_ms=elapsed,
                observer_status=manifest["observer_status"],
                diagnostics=result.stderr.decode("utf-8", "replace"), products=manifest["products"],
                stream_bytes=len(raw))


def file_stamp(st):
    seconds, nanos = divmod(st.st_mtime_ns, 10**9)
    changed, changed_nanos = divmod(st.st_ctime_ns, 10**9)
    return [st.st_dev, st.st_ino, st.st_size, seconds, nanos, changed, changed_nanos]


def freshness(config, dependencies, evidence):
    try:
        if HOST != config["host"] or sha(Path(config["compiler"]["path"]).read_bytes()) != config["compiler"]["sha256"]:
            return "desatualizado", "executável ou plataforma alterada"
        for dependency in dependencies:
            path = dependency["path"]
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), "rb") as stream:
                before = os.fstat(stream.fileno())
                if not stat.S_ISREG(before.st_mode) or file_stamp(before) != dependency["stamp"]:
                    return "desatualizado", f"revisão física alterada: {path}"
                data = stream.read(before.st_size + 1)
                if (file_stamp(os.fstat(stream.fileno())) != dependency["stamp"] or
                        file_stamp(os.stat(path)) != dependency["stamp"] or sha(data) != dependency["sha256"]):
                    return "desatualizado", f"revisão física alterada: {path}"
        for attempt in evidence["attempts"]:
            try:
                os.stat(attempt["path"])
            except FileNotFoundError:
                continue
            except NotADirectoryError:
                continue
            return "desatualizado", f"novo candidato na busca do PP: {attempt['path']}"
    except (FileNotFoundError, NotADirectoryError) as exc:
        return "desatualizado", f"entrada ou executável ausente: {exc.filename}"
    except OSError as exc:
        return "desconhecido", f"revalidação indisponível: {exc.filename}: {exc.strerror}"
    return "atual", None


def import_run(area, ticket, before_commit=None):
    started = perf_counter()
    folder = area / "runs" / str(ticket)
    manifest = json.loads((folder / "manifest.json").read_text())
    config = manifest["recipe"]
    profile = digest(config)
    with closing(db_open(area)) as db:
        reservation = db.execute("SELECT run,unit,profile FROM ticket WHERE id=?", (ticket,)).fetchone()
        require(reservation and tuple(reservation) == (manifest["run"], config["unit"], profile) and
                manifest["ticket"] == ticket and manifest["profile"] == profile and
                manifest["argv"] == command(config, config["compiler"]["path"], folder / "products"),
                "receita ou reserva incompatível")
        require(all(sha((folder / name).read_bytes()) == manifest["diagnostics"][name]
                    for name in ("stdout", "stderr")), "diagnósticos incompatíveis")
        require(manifest["status"] == 0, "compilação inválida")
        eventfile = folder / "events.tsv"
        require(eventfile.is_file(), "observador sem fluxo")
        raw = eventfile.read_bytes()
        require(manifest["stream"] == dict(sha256=sha(raw), bytes=len(raw)), "integridade do transporte")
        products = {path.name: dict(sha256=sha(path.read_bytes()), bytes=path.stat().st_size)
                    for path in (folder / "products").iterdir()}
        require(manifest["products"] == products and {".c", ".ppo", ".ppt"} <=
                {Path(name).suffix for name in products}, "produtos ausentes ou incompatíveis")
        declarations, references, dependencies, evidence = decode(raw, manifest["run"], config, manifest["status"])
        seal = digest(manifest)
        evidence["collection"] = manifest
        key = (config["unit"], profile)
        db.execute("BEGIN IMMEDIATE")
        current = db.execute("SELECT generation FROM active WHERE unit=? AND profile=?", key).fetchone()
        require(not current or current[0] <= ticket, "coleta anterior à geração ativa")
        present = db.execute("SELECT seal FROM generation WHERE id=?", (ticket,)).fetchone()
        verdict, reason = freshness(config, dependencies, evidence)
        require(verdict == "atual", reason)
        if present:
            require(present[0] == seal, "geração existente com outro selo")
        else:
            db.execute("INSERT INTO generation VALUES(?,?,?,?,?,?)",
                       (ticket, *key, seal, canonical(config), canonical(evidence)))
            db.executemany("INSERT INTO dependency VALUES(:generation,:path,:sha256,:stamp)",
                           (dict(dep, generation=ticket, stamp=canonical(dep["stamp"])) for dep in dependencies))
            db.executemany("INSERT INTO missing VALUES(?,?,?,?)",
                           ((ticket, i, miss["path"], miss["errno"])
                            for i, miss in enumerate(evidence["attempts"])))
            db.executemany("INSERT INTO declaration VALUES(:generation,:identity,:file,:line,:column,"
                           ":start,:end,:name,:owner)",
                           (dict(row, generation=ticket) for row in declarations.values()))
            db.executemany("INSERT INTO reference VALUES(:generation,:identity,:file,:line,:column,:start,:end,:access)",
                           (dict(row, generation=ticket) for row in references))
            db.execute("INSERT INTO active VALUES(?,?,?) ON CONFLICT(unit,profile) DO UPDATE "
                       "SET generation=excluded.generation", (*key, ticket))
            if before_commit:
                before_commit()
            verdict, reason = freshness(config, dependencies, evidence)
            require(verdict == "atual", reason)
        db.commit()
    return dict(state="atual", observer_status="validado", generation=ticket, profile=profile, idempotent=bool(present),
                counts=dict(declarations=len(declarations), references=len(references),
                            dependencies=len(dependencies), attempts=len(evidence["attempts"])),
                import_ms=milliseconds(started))


def select(db, unit, profile, history):
    if history is not None:
        rows = db.execute("SELECT id,profile,recipe FROM generation WHERE unit=? AND id=?", (unit, history)).fetchall()
    else:
        rows = db.execute("SELECT g.id,g.profile,g.recipe FROM generation g JOIN active a ON a.generation=g.id "
                          "WHERE a.unit=? AND (? IS NULL OR a.profile=?) ORDER BY a.profile",
                          (unit, profile, profile)).fetchall()
    if profile is not None:
        rows = [row for row in rows if row["profile"] == profile]
    return rows


def loc(row):
    return dict(file=row["file"], line=row["line"], column=row["column_number"],
                interval=[row["start"], row["end"]])


def query(area, unit, profile=None, history=None, position=None, identity=None, details=False):
    start = perf_counter()
    answer = dict(unit=unit, coverage=COVERAGE)
    with closing(db_open(area)) as db:
        db.execute("BEGIN")
        rows = select(db, unit, profile, history)
        if len(rows) != 1:
            reason = "perfis ambíguos" if rows else "contexto sem geração"
            return dict(answer, state="desconhecido", reason=reason, profiles=[row["profile"] for row in rows])
        generation = rows[0]
        g = generation["id"]
        config = json.loads(generation["recipe"])
        require(digest(config) == generation["profile"] and config["unit"] == unit,
                "receita persistida incompatível com o contexto")
        attempts = [dict(row) for row in db.execute("SELECT path,errno FROM missing WHERE generation=? "
                                                    "ORDER BY ordinal", (g,))]
        dependencies = [dict(path=row["file"], stamp=json.loads(row["stamp"]), sha256=row["revision"])
                        for row in db.execute("SELECT * FROM dependency WHERE generation=?", (g,))]
        answer.update(generation=g, profile=generation["profile"], emission=f"gc{config['mode']}")
        validation = perf_counter()
        state, reason = ("histórico", None) if history is not None else freshness(config, dependencies,
                                                                                {"attempts": attempts})
        validation_ms = milliseconds(validation)
        answer.update(state=state)
        if position:
            file, line, column = position
            answer["position"] = dict(file=file, line=line, column=column)
        if identity is not None:
            requested, identity = identity
            if requested != g:
                return dict(answer, reason=reason or "identidade fora do contexto solicitado")
        if reason:
            answer["reason"] = reason
        if state in ("atual", "histórico") and (position or identity is not None):
            if position:
                candidates = []
                for table in ("declaration", "reference"):
                    candidates.extend((table, row) for row in db.execute(
                        f"SELECT * FROM {table} WHERE generation=? AND file=? AND line=? AND "
                        "column_number<=? AND column_number+end-start>?", (g, file, line, column, column)))
                if len(candidates) == 1:
                    table, hit = candidates[0]
                    identity = hit["identity"]
                    answer["occurrence"] = dict(loc(hit), role="declaração" if table == "declaration" else "uso")
                    if table == "reference":
                        answer["occurrence"]["access"] = hit["access"]
                else:
                    answer["reason"] = ("origem ambígua" if candidates else "sem vínculo observado no recorte")
            if identity is not None:
                decl = db.execute("SELECT * FROM declaration WHERE generation=? AND identity=?", (g, identity)).fetchone()
                if decl:
                    answer["declaration"] = dict(loc(decl), owner=decl["owner"], name=decl["name"],
                                                 identity=f"{g}:{identity}",
                                                 revision=next(dep["sha256"] for dep in dependencies
                                                               if dep["path"] == decl["file"]))
                    answer["references"] = [dict(loc(row), access=row["access"]) for row in db.execute(
                        "SELECT * FROM reference WHERE generation=? AND identity=? ORDER BY file,start,end", (g, identity))]
                    answer["count"] = len(answer["references"])
                else:
                    answer["reason"] = "identidade fora da geração consultada"
            if "declaration" not in answer:
                answer["binding"] = "desconhecido"
        if details:
            answer["provenance"] = json.loads(db.execute("SELECT provenance FROM generation WHERE id=?",
                                                         (g,)).fetchone()[0])
            answer["dependencies"] = dependencies
            answer["timing_ms"] = dict(revalidation=validation_ms, database_and_projection=round(
                max(0, milliseconds(start) - validation_ms), 3))
    return answer


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area", type=Path)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("prepare")
    for verb in ("collect", "index"):
        sub = commands.add_parser(verb)
        sub.add_argument("source")
        sub.add_argument("-I", "--include", action="append", default=[])
        sub.add_argument("-D", "--define", action="append", default=[])
        sub.add_argument("--mode", type=int, choices=[0, 3], default=0)
    commands.add_parser("import").add_argument("ticket", type=int)
    for verb in ("at", "refs", "verify", "update"):
        sub = commands.add_parser(verb)
        sub.add_argument("source")
        sub.add_argument("--profile")
        if verb != "update":
            sub.add_argument("--history", type=int)
            sub.add_argument("--details", action="store_true")
        if verb == "at":
            sub.add_argument("line", type=int)
            sub.add_argument("column", type=int)
            sub.add_argument("--file")
        if verb == "refs":
            sub.add_argument("identity", help="identidade pública retornada por at")
    return parser.parse_args()


def main(args):
    area = args.area.resolve()
    require(area.is_dir() and area.parent == Path("/tmp") and area.name.startswith("hb-up17."),
            "use a área criada por mktemp -d /tmp/hb-up17.XXXXXXXX")
    action = args.action
    if action == "prepare":
        prepared = build(area / "build")
        with closing(db_open(area, create=True)):
            return prepared
    if action == "import":
        return import_run(area, args.ticket)
    unit = normalized(args.source)
    if action in ("index", "collect"):
        config = recipe(area, unit, args.include, args.define, args.mode)
        collection = collect(area, config)
        if action == "index":
            return collect_and_import(area, collection)
        return collection
    if action == "update":
        with closing(db_open(area)) as db:
            rows = select(db, unit, args.profile, None)
        require(len(rows) == 1, "update requer contexto ativo inequívoco")
        return collect_and_import(area, collect(area, json.loads(rows[0]["recipe"])))
    position = identity = None
    if action == "at":
        require(args.line > 0 and args.column > 0, "linha e coluna devem ser positivas")
        position = normalized(args.file or unit), args.line, args.column
    if action == "refs":
        generation, number = map(int, args.identity.split(":"))
        identity = generation, number
    return query(area, unit, args.profile, args.history, position, identity, args.details)


def collect_and_import(area, collection):
    try:
        return dict(import_run(area, collection["ticket"]), collection=collection)
    except (ValueError, sqlite3.Error, OSError, KeyError) as exc:
        return dict(state="inválido", reason=str(exc), collection=collection)


if __name__ == "__main__":
    try:
        output = main(cli())
    except (ValueError, sqlite3.Error, OSError, KeyError, subprocess.SubprocessError) as exc:
        output = dict(state="inválido", reason=str(exc))
    print(canonical(output))
    sys.exit(2 if output.get("state") == "inválido" else 0)
