"""CLI de compilação observada, publicação e consulta de uma unidade."""
from contextlib import closing
import json
import os
from pathlib import Path
import platform
import re
import sqlite3
import stat
import subprocess
import tempfile
from time import perf_counter
from uuid import uuid4

from build import ENV, LAB, sha
from transport import READABLE_ABIS, Rejected, decode, require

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
    require(not path.is_symlink(), "índice deve pertencer à área hbci")
    db = sqlite3.connect(f"{path.as_uri()}?mode={'rwc' if create else 'rw'}", uri=True,
                         isolation_level=None, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA trusted_schema=OFF")
    db.execute("PRAGMA temp_store=MEMORY")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if create and version == 0:
        db.executescript((LAB / "schema.sql").read_text())
        version = 201
    if version != 201:
        db.close()
        raise Rejected("versão de banco incompatível")
    return db


def normalized(path):
    return os.path.abspath(os.fspath(path))


def recipe(area, source, includes, defines, mode, *, installation, cwd):
    source = normalized(source)
    directories = [normalized(entry) for entry in includes]
    require(Path(source).suffix.lower() == ".prg", "esperado um único arquivo PRG")
    require(all(re.fullmatch(r"[A-Za-z0-9 /_.+-]+", item) for item in [str(area), str(cwd), source, *directories]),
            "caminho fora do alfabeto suportado nesta receita")
    names = [item.split("=", 1)[0] for item in defines]
    require(all(re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]*(?:=[a-zA-Z_0-9]+)?", item)
                for item in defines) and len(set(names)) == len(names) and
            not set(names) & {item.split("=")[0] for item in FIXED_DEFINES}, "defines fora do recorte")
    require(mode in (0, 1, 2, 3), "modalidade fora do recorte")
    build_data = json.loads((installation / "build/build.json").read_text())
    require(build_data.get("observer_abi", 6) in READABLE_ABIS, "ABI do observador instalado incompatível")
    compiler = build_data["binaries"]["observed"]
    return dict(unit=source, cwd=str(cwd), includes=directories, defines=[*defines, *FIXED_DEFINES],
                mode=mode, environment=ENV, host=HOST, compiler=compiler,
                observer=build_data["instrument_sha256"], standard_sha256=build_data["standard_sha256"],
                declared_type_tokens={str(code): name for name, code in build_data["token_codes"].items()
                                      if name.startswith("AS_")},
                origin="invocação direta", builtin="padrão embutido", argv_response_files=[])


def command(config, binary, products):
    # Output routing is invocation-specific. Search paths and defines retain user order.
    destination = str(products) + os.sep
    if "captured_options" in config:
        return [str(binary), config["unit"], *config["captured_options"],
                "-o" + destination, "-p" + destination, "-p+"]
    return [str(binary), config["unit"], "-m", "-n", "-q0", f"-gc{config['mode']}",
            *([f"-w{config['warnings']}"] if "warnings" in config else []),
            *("-i" + name for name in config["includes"]),
            *("-d" + value for value in config["defines"]),
            *(["-undef:HB_COMPAT_C53"] if config.get("without_c53") else []),
            "-o" + destination, "-p" + destination, "-p+"]


def invoke(config, binary, products, run=None, events=None):
    products.mkdir()
    env = dict(config["environment"], TMPDIR=str(products))
    if run:
        env.update(UP18B_EVENTS=str(events), UP18B_RUN=run)
    argv = command(config, binary, products)
    started = perf_counter()
    process = subprocess.run(argv, cwd=config["cwd"], env=env, capture_output=True, timeout=60)
    elapsed = milliseconds(started)
    artifacts = {path.name: path.read_bytes() for path in sorted(products.iterdir())}
    return process, artifacts, argv, elapsed


def verify_pragma_parity(folder, config, products, manifest):
    build_data = json.loads((LAB / "build/build.json").read_text())
    reference = build_data["binaries"]["reference"]
    require(sha(Path(reference["path"]).read_bytes()) == reference["sha256"],
            "compilador oficial de referência alterado")
    destination = os.fsencode(folder / "products")
    diagnostics = {key: (folder / key).read_bytes() for key in ("stdout", "stderr")}
    require(all(sha(data) == manifest["diagnostics"][key] for key, data in diagnostics.items()),
            "diagnósticos observados alterados durante teste de paridade")
    expected = {key: data.replace(destination, b"$OUTPUT") for key, data in diagnostics.items()}
    with tempfile.TemporaryDirectory(prefix="verify-gc-", dir=folder) as tmp:
        for variant, binary in (("official", reference), ("observer_off", config["compiler"])):
            output = Path(tmp) / variant
            status, artifacts, _, _ = invoke(config, binary["path"], output)
            candidate = {name: dict(sha256=sha(data), bytes=len(data)) for name, data in artifacts.items()}
            require(status.returncode == manifest["status"], f"pragma de emissão sem paridade de status ({variant})")
            require(candidate == products, f"pragma de emissão sem paridade de produtos ({variant})")
            require(all(data.replace(os.fsencode(output), b"$OUTPUT") == expected[key]
                        for key, data in (("stdout", status.stdout), ("stderr", status.stderr))),
                    f"pragma de emissão sem paridade de diagnósticos ({variant})")
    return dict(variants=["official", "observer_off", "observer_on"], products=products,
                diagnostic_normalization="output_directory")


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
    if "protocol" in config:
        require(config["protocol"] == 1, "protocolo desconhecido")
    raw = events.read_bytes() if events.is_file() else b""
    manifest = dict(run=run, ticket=ticket, profile=profile, recipe=config, argv=argv,
                    status=result.returncode, observer_status="pendente" if raw else "sem fluxo",
                    diagnostics={} if "protocol" in config else {name: sha(data) for name, data in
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


class Validation:
    """Memoize physical checks only within one pass over an index."""
    def __init__(self):
        self.files = {}
        self.compilers = {}
        self.missing = {}

    def compiler(self, path):
        if path not in self.compilers:
            self.compilers[path] = sha(Path(path).read_bytes())
        return self.compilers[path]

    def document(self, path, stamp, revision):
        key = (path, tuple(stamp), revision)
        if key not in self.files:
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), "rb") as stream:
                before = os.fstat(stream.fileno())
                valid = stat.S_ISREG(before.st_mode) and file_stamp(before) == stamp
                if valid:
                    data = stream.read(before.st_size + 1)
                    valid = (file_stamp(os.fstat(stream.fileno())) == stamp and
                             file_stamp(os.stat(path)) == stamp and sha(data) == revision)
                self.files[key] = valid
        return self.files[key]

    def appeared(self, path):
        if path not in self.missing:
            try:
                os.stat(path)
            except (FileNotFoundError, NotADirectoryError):
                self.missing[path] = False
            else:
                self.missing[path] = True
        return self.missing[path]


def freshness(config, dependencies, evidence, validation=None):
    validation = validation or Validation()
    try:
        if not Path(config["cwd"]).is_dir():
            return "desatualizado", "diretório da receita indisponível"
        compiler = config["compiler"]
        if HOST != config["host"] or validation.compiler(compiler["path"]) != compiler["sha256"]:
            return "desatualizado", "executável ou plataforma alterada"
        for dep in dependencies:
            path = dep["path"]
            if not validation.document(path, dep["stamp"], dep["sha256"]):
                return "desatualizado", f"revisão física alterada: {path}"
        for attempt in evidence["attempts"]:
            if validation.appeared(attempt["path"]):
                return "desatualizado", f"novo candidato na busca do PP: {attempt['path']}"
    except (FileNotFoundError, NotADirectoryError) as exc:
        return "desatualizado", f"entrada ou executável ausente: {exc.filename}"
    except OSError as exc:
        return "desconhecido", f"revalidação indisponível: {exc.filename}: {exc.strerror}"
    return "atual", None


def relation_digest(evidence, generation, profile, unit):
    # Normalize integer handles to JSON object keys before hashing.
    facts = [evidence[k] for k in ("collection", "expression_digest", "relations", "symbols", "origin_graph")]
    return digest([generation, profile, unit, json.loads(canonical(facts))])


def declaration_seal(db, generation, profile, unit, evidence):
    rows = [tuple(row) for row in db.execute(
        "SELECT * FROM declaration WHERE generation=? ORDER BY identity", (generation,))]
    return digest([generation, profile, unit, rows, evidence["collection"],
                   evidence["declared_types"], evidence["origin_graph"], evidence["transport"]])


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
        require("protocol" in config or all(sha((folder / name).read_bytes()) == manifest["diagnostics"][name]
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
        decode_start = perf_counter()
        facts = decode(raw, manifest["run"], config, manifest["status"])
        decode_ms = milliseconds(decode_start)
        persistence_start = perf_counter()
        declarations, references = facts["declarations"], facts["references"]
        dependencies, evidence, gaps = facts["dependencies"], facts["evidence"], facts["gaps"]
        if evidence["emission_mode"]["directives"]:
            require("protocol" not in config, "pragma de emissão fora do recorte S3")
            evidence["emission_mode"]["parity"] = verify_pragma_parity(folder, config, products, manifest)
        if config["origin"] == "hbmk2_replay":
            evidence["compiler_invocation"] = dict(
                origin="replay_validated", argv=manifest["argv"], cwd=config["cwd"],
                status=manifest["status"], products=manifest["products"],
                plan=config["captured_recipe"])
        seal = digest(manifest)
        evidence["collection"] = manifest
        evidence["expression_digest"] = digest([manifest["run"], manifest["profile"],
                                                {str(k): v for k, v in evidence["expression_origins"].items()}])
        evidence["relation_digest"] = relation_digest(evidence, ticket, profile, config["unit"])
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
            db.executemany("INSERT INTO scope VALUES(:generation,:identity,:parent,:category,:name,:static,:visibility,"
                           ":file,:line,:column,:start,:end)",
                           (dict(dict.fromkeys(("file", "line", "column", "start", "end")),
                                 **(row["position"] or {})) | dict(visibility=row.get("visibility")) | dict(row, generation=ticket)
                            for row in facts["scopes"]))
            db.executemany("INSERT INTO invocation VALUES(:generation,:file,:line,:column,:start,:end,"
                           ":owner_id,:target,:name,:kind,:symbol,:events,:deferred,:local_entry)",
                           (dict(row, generation=ticket,
                                 deferred=bool(evidence["symbols"][row["symbol"]].get("deferred")),
                                 local_entry=bool(evidence["symbols"][row["symbol"]].get("local")))
                            for row in facts["invocations"]))
            db.executemany("INSERT INTO declaration VALUES(:generation,:identity,:file,:line,:column,"
                           ":start,:end,:name,:owner,:owner_id,:category,:initialization)",
                           (dict(row, generation=ticket) for row in declarations.values()))
            db.execute("CREATE TABLE IF NOT EXISTS declaration_receipt ("
                       "generation INTEGER PRIMARY KEY REFERENCES generation(id) ON DELETE CASCADE,"
                       "seal TEXT NOT NULL)")
            db.execute("INSERT INTO declaration_receipt VALUES(?,?)",
                       (ticket, declaration_seal(db, ticket, profile, config["unit"], json.loads(canonical(evidence)))))
            db.executemany("INSERT INTO reference VALUES(:generation,:identity,:file,:line,:column,"
                           ":start,:end,:owner_id,:captures,:access,:events,:native_events)",
                           (dict(row, generation=ticket, events=canonical(row["events"]),
                                 native_events=canonical(row["native_events"]),
                                 captures=canonical(row["captures"])) for row in references))
            db.executemany("INSERT INTO capture VALUES(:generation,:identity,:holder,:target,:slot,:emitted_slot)",
                           (dict(row, generation=ticket) for row in facts["captures"]))
            db.executemany("INSERT INTO position_gap VALUES(:generation,:file,:line,:column,:start,:end,:reason)",
                           (dict(row, generation=ticket) for row in gaps))
            db.execute("INSERT INTO active VALUES(?,?,?) ON CONFLICT(unit,profile) DO UPDATE "
                       "SET generation=excluded.generation", (*key, ticket))
            if before_commit:
                before_commit()
            verdict, reason = freshness(config, dependencies, evidence)
            require(verdict == "atual", reason)
        db.commit()
    return dict(state="atual", observer_status="validado", generation=ticket, profile=profile, idempotent=bool(present),
                counts=dict(declarations=len(declarations), references=len(references),
                            scopes=len(facts["scopes"]), calls=len(facts["invocations"]),
                            captures=len(facts["captures"]), dependencies=len(dependencies), attempts=len(evidence["attempts"])),
                import_ms=milliseconds(started), decode_ms=decode_ms,
                persist_ms=milliseconds(persistence_start))


def rows_at(db, table, generation, position):
    file, line, column = position
    return db.execute(f"SELECT * FROM {table} WHERE generation=? AND file=? AND line=? AND "
                      "column_number<=? AND column_number+end-start>?",
                      (generation, file, line, column, column))
