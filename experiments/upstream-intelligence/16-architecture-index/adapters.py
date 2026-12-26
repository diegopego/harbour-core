"""Adaptadores das projeções publicadas 11–15, esquema de origem 1."""
import gzip
import json

from storage import LAB, ROOT, Writer, canonical, digest, document, seal


def publication(directory):
    publisher = LAB.parent / directory
    results = publisher / "results"
    compressed = results / "observations.json.gz"
    path = compressed if compressed.exists() else results / "observations.json"
    stored = path.read_bytes()
    raw = gzip.decompress(stored) if path == compressed else stored
    checksum = json.loads((results / "repeat.json").read_bytes())["sha256"]
    data = json.loads(raw)
    if digest(raw) != checksum or data["schema"] != 1:
        raise ValueError(f"publicação alterada ou incompatível: {directory}")
    return path.relative_to(ROOT).as_posix(), checksum, len(stored), len(raw), data


def import_sample(db, sample):
    sizes = {}
    for directory, units in sample.items():
        path, checksum, stored, raw, data = publication(directory)
        series = int(directory.split("-", 1)[0])
        sizes[series] = [stored, raw]
        meta = {k: data[k] for k in ("build", "core", "observer", "environment", "abi", "macros") if k in data}
        existing = db.execute("SELECT id FROM evidence WHERE path=? AND sha256=?", (path, checksum)).fetchone()
        if existing:
            continue
        evidence = db.execute("INSERT INTO evidence(series,path,schema_version,sha256,metadata) VALUES(?,?,?,?,?)",
                              (series, path, data["schema"], checksum, canonical(meta))).lastrowid
        bridge = NativeC(db, evidence, data) if series == 15 else None
        selected = set()
        for index, case in enumerate(data["cases"]):
            if case["unit"] in units:
                selected.add(case["unit"])
                ingest_case(db, evidence, series, directory, index, case, bridge)
        if selected != set(units):
            raise ValueError(f"unidades ausentes: {set(units) - selected}")
    return sizes


def read_source(path, meta):
    candidate = ROOT / path
    if candidate.is_file():
        raw = candidate.read_bytes()
        if digest(raw) == meta["sha256"] and len(raw) == meta["bytes"]:
            return raw
    return None


def language(path):
    return {".c": "c", ".h": "c", ".prg": "harbour", ".ch": "harbour-pp"}.get(
        "." + path.rsplit(".", 1)[-1], "bytes")


def source_doc(db, path, meta):
    key = document(db, path, path, meta)
    db.execute("INSERT OR IGNORE INTO region VALUES(?,?,?,?,?)",
               (key, meta["sha256"], 0, meta["bytes"], language(path)))
    return key, meta["sha256"], meta["bytes"], read_source(path, meta)


def ingest_case(db, evidence, series, directory, index, case, bridge=None):
    files = case["files"]
    if series < 15 and case["integrity"] != seal({k: v for k, v in case.items() if k != "integrity"}):
        raise ValueError("selo da coleta divergente")
    # A publicação 15 ordenou as chaves internamente após calcular a revisão.
    entries = sorted((path, dict(sha256=meta["sha256"], bytes=meta["bytes"])) for path, meta in files.items())
    encoded = json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + "\n"
    if case["unit"] not in files or digest(encoded.encode()) != case["revision"]:
        raise ValueError("revisão de entradas divergente")
    if case["valid"] and (not all(all(p.values()) for p in case["parity"].values())
                          or not all(case["B_equals_C"].values())):
        raise ValueError("declaração de paridade inconsistente")
    unit = case["unit"]
    main = case.get("path") or (unit if "/" in unit else f"experiments/upstream-intelligence/{directory}/fixtures/{unit}")
    paths = {p: source_doc(db, main if p == unit else p, value) for p, value in files.items()}
    db.execute("INSERT OR IGNORE INTO unit(label,document,language) VALUES(?,?,?)",
               (main, paths[unit][0], "harbour"))
    uid = db.execute("SELECT id FROM unit WHERE label=?", (main,)).fetchone()[0]
    recipe = canonical(dict(argv=case["options"], manifesto="parcial"))
    db.execute("INSERT OR IGNORE INTO profile(unit,label,recipe) VALUES(?,?,?)",
               (uid, case["profile"], recipe))
    pid = db.execute("SELECT id FROM profile WHERE unit=? AND label=? AND recipe=?",
                     (uid, case["profile"], recipe)).fetchone()[0]
    pointer = f"/cases/{index}"
    meta = {k: case[k] for k in ("runs", "pp_primary_lines", "flow_hashes", "object", "parity") if k in case}
    cid = db.execute("INSERT INTO collection(evidence,locator,unit,profile,input_revision,valid,synthetic,metadata) "
                     "VALUES(?,?,?,?,?,?,0,?)",
                     (evidence, pointer, uid, pid, case["revision"], case["valid"], canonical(meta))).lastrowid
    db.executemany("INSERT INTO dependency VALUES(?,?,?,?)",
                   [(cid, item[0], item[1], "entrada" if name == unit else "include_observado")
                    for name, item in paths.items()])
    writer = Writer(db, evidence, cid, paths)
    if not case["valid"]:
        return
    if series < 15:
        harbour(writer, pointer, case, series)
    else:
        bridge.unit(writer, pointer, case)


def records(w, pointer, rows, kind, name=lambda row: row.get("name"), key=lambda row: row["id"]):
    return [w.fact(kind, key(row), f"{pointer}/{i}", row, name(row)) for i, row in enumerate(rows)]


def harbour(w, pointer, case, series):
    records(w, pointer + "/functions", case["functions"], "função",
            name=lambda row: row.get("registered_name", row.get("name")))
    if series <= 12:
        variables(w, pointer, case)
    if series == 13:
        records(w, pointer + "/blocks", case["blocks"], "bloco")
        for stream, rows in case["events"].items():
            records(w, f"{pointer}/events/{stream}", rows, f"nativo:{stream}",
                    key=lambda row: row["event"])
        for i, row in enumerate(case["uses"]):
            ref(w, f"{pointer}/uses/{i}", row)
    if series == 14:
        messages(w, pointer, case)


def variables(w, pointer, case):
    name = lambda row: row["origin"].get("lexer_name")
    records(w, pointer + "/declarations", case["declarations"], "declaração", name)
    native = case.get("native", {})
    kinds = {"block": "bloco", "capture": "captura", "resolve": "resolução"}
    for stream, rows in native.items():
        records(w, f"{pointer}/native/{stream}", rows, kinds.get(stream, f"nativo:{stream}"),
                key=lambda row: row.get("id", row["event"]))
    for row in native.get("resolve", ()):
        if row["capture"]:
            w.link(w.lookup("resolução", row["event"]), "descritor", w.lookup("captura", row["capture"]))
    for row in native.get("capture", ()):
        w.link(w.lookup("captura", row["id"]), "declaração", w.lookup("declaração", row["declaration"]))
    for index, row in enumerate(case["uses"]):
        source = w.fact("variável", row["id"], f"{pointer}/uses/{index}", row, name(row),
                        "confirmado" if row["declaration"] is not None else "desconhecido")
        if row["declaration"] is not None:
            w.link(source, "declaração", w.lookup("declaração", row["declaration"]))
        if row["function"]:
            w.link(source, "proprietário", w.lookup("função", row["function"]))
        if row.get("block"):
            w.link(source, "bloco", w.lookup("bloco", row["block"]))
        for order, event in enumerate(row.get("selections", ())):
            w.link(source, "resolução", w.lookup("resolução", event), order)


def ref(w, pointer, row, native=True):
    kind = {"referencia": "referência", "comando": "chamada", "expressao": "chamada"}.get(row["kind"], row["kind"])
    state = row.get("state", "")
    fact = w.fact(kind, row["id"], pointer, row, row.get("name"),
                  "confirmado" if row.get("declaration") is not None or state == "sem_definicao_local_comprovada"
                  else "parcial")
    for edge, field, target in (("declaração", "declaration", "função"), ("proprietário", "owner", "função"),
                                ("bloco", "block", "bloco")):
        if row.get(field) and (target, str(row[field])) in w.keys:
            w.link(fact, edge, w.lookup(target, row[field]))
        elif row.get(field) and native and field == "declaration":
            raise ValueError("declaração referenciada ausente")
    for order, event in enumerate(row.get("selections", ())):
        if ("nativo:select", str(event)) in w.keys:
            w.link(fact, "resolução", w.lookup("nativo:select", event), order)
    return fact


def messages(w, pointer, case):
    for group in ("direct_calls", "references"):
        for i, row in enumerate(case[group]):
            ref(w, f"{pointer}/{group}/{i}", row)
    for i, message in enumerate(case["messages"]):
        base = f"{pointer}/messages/{i}"
        fact = w.fact("expressão de envio", message["expression"], base, message, message["normalized"])
        if message["owner"]:
            w.link(fact, "proprietário", w.lookup("função", message["owner"]))
        for j, op in enumerate(message["operations"]):
            name = op["symbol"]["name"] if op.get("symbol") else message["normalized"]
            operation = w.fact("envio", op["id"], f"{base}/operations/{j}", op, name,
                               "confirmado" if op["confirmed"] else "parcial", op["id"], message["origin"])
            w.link(operation, "expressão", fact)
    records(w, pointer + "/classes", case["classes"], "classe", key=lambda row: row["owner"])
    for i, row in enumerate(case["installations"]):
        implementation = row["implementation"]
        fact = w.fact("instalação emitida", i, f"{pointer}/installations/{i}", row, row["method"],
                      "confirmado" if implementation else "parcial", row["operation"],
                      row["selector_argument"]["origin"])
        w.link(fact, "classe", w.lookup("classe", row["class_owner"]))
        w.link(fact, "envio de instalação", w.lookup("envio", row["operation"]))
        if implementation:
            w.link(fact, "implementação", w.lookup("função", implementation))


class NativeC:
    """Indexa os elos medidos. Confere os registros de seleção do GNU ld v1."""

    def __init__(self, db, evidence, data):
        self.db = db
        self.data = data
        self.definitions = {}
        self.builds = {}
        paths = {row["source"]: source_doc(db, row["source"], row["source_bytes"])
                 for row in data["definitions"]}
        self.writer = Writer(db, evidence, paths=paths)
        for name, obj in data["objects"].items():
            self.writer.fact("objeto", name, f"/objects/{name}", obj, name)
        for name, archive in data["archives"].items():
            fact = self.writer.fact("archive", name, f"/archives/{name}", archive, name)
            for order, (member, meta) in enumerate(archive["members"].items()):
                member_id = self.writer.fact("membro", (name, member), f"/archives/{name}/members/{member}", meta, member)
                self.writer.link(fact, "membro", member_id, order)
        for name, macro in data["macros"].items():
            self.writer.fact("macro C", name, f"/macros/{name}", macro, name)
        for i, definition in enumerate(data["definitions"]):
            name = definition["symbol"]["name"]
            source = definition["source"]
            loc = f"/definitions/{i}"
            origin = dict(sites=[dict(definition["invocation"], path=source)])
            fact = self.writer.fact("definição C", i, loc, definition, name, origin=origin)
            self.definitions.setdefault(name, []).append((fact, definition))
            self.writer.link(fact, "objeto", self.writer.lookup("objeto", definition["object"]))
            self.writer.link(fact, "macro", self.writer.lookup("macro C", definition["macro"]))
            for j, call in enumerate(definition["calls"]):
                origin = dict(sites=[dict(call["site"], path=source)])
                child = self.writer.fact("chamada C interna", (i, j), f"{loc}/calls/{j}", call, call["name"],
                                         origin=origin)
                self.writer.link(fact, "chamada interna", child, j)
        for label, link in data["links"].items():
            self.builds[label] = db.execute("INSERT INTO build(evidence,label,configuration,locator) VALUES(?,?,?,?)",
                                            (evidence, label, canonical(link), f"/links/{label}")).lastrowid
            objects = set(link["input_objects"])
            for archive in data["archives"].values():
                if archive["filename"] in link["command"]:
                    objects.update(archive["members"])
            deps = {}
            for obj in sorted(objects):
                for path, meta in data["objects"].get(obj, {}).get("dependencies", {}).items():
                    if path.startswith("<checkout>/"):
                        path = path.removeprefix("<checkout>/")
                        if path in deps and deps[path] != meta["sha256"]:
                            raise ValueError("link com entradas de revisões incompatíveis")
                        deps[path] = meta["sha256"]
            db.executemany("INSERT INTO build_dependency VALUES(?,?,?)",
                           [(self.builds[label], path, revision) for path, revision in sorted(deps.items())])

    def unit(self, w, pointer, case):
        rows = case.get("generated", {}).get("rows", ())
        for index, row in enumerate(rows):
            slot = row["slot"]
            loc = f"{pointer}/generated/rows/{index}"
            entry = w.fact("entrada C gerada", slot, loc, row, row["c_symbol"])
            w.link(entry, "objeto", self.writer.lookup("objeto", case["object"]))
            extern = row["elf_symbol"] and row["elf_symbol"]["section"] == "UND"
            if row.get("relocation"):
                rel = w.fact("relocação", slot, loc + "/relocation", row["relocation"], row["c_symbol"])
                w.link(entry, "relocação", rel)
            possible = [(key, definition) for key, definition in self.definitions.get(row["c_symbol"], ())
                        if extern and definition["symbol"]["bind"] == "GLOBAL"]
            for order, (key, _) in enumerate(possible):
                w.link(entry, "candidato", key, order)
            for label, build_id in self.builds.items():
                link = self.data["links"][label]
                if case["object"] not in link["input_objects"]:
                    continue
                provider, reason = self.provider(case, row, link, possible)
                self.db.execute("INSERT INTO selection VALUES(?,?,?,?,?)",
                                (build_id, entry, provider, reason, f"/links/{label}"))
        for index, use in enumerate(case["uses"]):
            loc = f"{pointer}/uses/{index}"
            for field in ("local_declaration", "owner_function"):
                declaration = use.get(field)
                if declaration and ("função", str(declaration["id"])) not in w.keys:
                    w.fact("função", declaration["id"], f"{loc}/{field}", declaration, declaration["name"])
            fact = ref(w, loc, use, native=False)
            for order, event in enumerate(use["selections"]):
                event_id = w.fact("resolução", event["event"], f"{loc}/selections/{order}", event)
                w.link(fact, "resolução", event_id, order)
            if use.get("table_slot") is not None:
                w.link(fact, "entrada C", w.lookup("entrada C gerada", use["table_slot"]))

    def provider(self, case, row, link, possible):
        """Validação estrutural de prova publicada, sem simular o linker."""
        if link["status"] or not link["map_present"]:
            return None, "ligação sem executável ou mapa"
        obj = case["object"]
        name = row["c_symbol"]
        if not row["elf_symbol"] or row["elf_symbol"]["section"] != "UND":
            return None, "sem referência externa comprovada"
        claim = link["selected"].get(name)
        if claim is None:
            return None, "seleção sem prova"
        if link["input_objects"][obj] != self.data["objects"][obj]["sha256"]:
            return None, "objeto divergente"
        provider = claim["provider"]
        start, size, owner = claim["contribution"]
        if (claim["caller"] != obj or claim["symbol"] != name or owner != provider
                or not start <= claim["address"] < start + size
                or not all(claim.get(k) for k in ("trace_reference", "trace_definition", "map"))
                or not all(any(line.endswith(suffix) for line in link["trace"]) for suffix in
                           (f": {obj}: reference to {name}", f": {provider}: definition of {name}"))):
            return None, "cadeia do linker incompleta"
        archive = self.data["archives"].get(claim["archive"])
        if (archive is None or archive["filename"] not in link["command"]
                or provider != f"{archive['filename']}({claim['member']})"
                or archive["bytes"]["sha256"] != claim["archive_sha256"]):
            return None, "archive sem prova"
        member = archive["members"].get(claim["member"])
        if member is None or member["sha256"] != claim["object_sha256"]:
            return None, "membro sem prova"
        matches = [key for key, definition in possible if definition["object"] == claim["member"]
                   and definition["object_sha256"] == member["sha256"]]
        return (matches[0], None) if len(matches) == 1 else (None, "definição sem proveniência")
