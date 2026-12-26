"""Consultas indexadas e compatibilidade das entradas observáveis."""
import gzip
import json

from storage import ROOT, canonical, digest


def scenario(db):
    row = db.execute("SELECT b.label,s.overlay FROM scenario s LEFT JOIN build b ON b.id=s.active_build").fetchone()
    return (row[0], json.loads(row[1])) if row else (None, {})


def activate(db, build, overlay):
    if build is None:
        selected = None
    else:
        selected = db.execute("SELECT id FROM build WHERE label=? AND json_extract(configuration,'$.status')=0",
                              (build,)).fetchone()
        if selected is None:
            raise ValueError("build medido válido ausente")
        selected = selected[0]
    db.execute("INSERT INTO scenario VALUES(1,?,?) ON CONFLICT(singleton) DO UPDATE "
               "SET active_build=excluded.active_build,overlay=excluded.overlay", (selected, canonical(overlay)))


def context(db, unit=None, profile=None, series=None):
    return list(db.execute("""
        SELECT c.*,e.series,u.label AS unit_label,d.path,p.label AS profile_label,p.recipe
        FROM collection c JOIN evidence e ON e.id=c.evidence JOIN unit u ON u.id=c.unit
        JOIN profile p ON p.id=c.profile LEFT JOIN document d ON d.id=u.document
        WHERE (? IS NULL OR u.label=? OR substr(u.label, -length(?)-1)='/'||?)
        AND (? IS NULL OR p.label=?) AND (? IS NULL OR e.series=?)
        ORDER BY e.series,u.label,p.label,c.locator""",
                           (unit, unit, unit, unit, profile, profile, series, series)))


def freshness(db, collections, overlay=None, reader=None):
    if overlay is None:
        _, overlay = scenario(db)
    cache = {}

    def disk(path):
        if path.startswith("/") or path.startswith("<"):
            return None
        try:
            return digest((ROOT / path).read_bytes())
        except OSError:
            return None

    def observed(path):
        if path not in cache:
            changes = overlay.get("bytes", {})
            cache[path] = changes[path] if path in changes else (reader or disk)(path)
        return cache[path]

    def differences(rows):
        return sorted({r["path"] for r in rows if r["path"] and observed(r["path"]) != r["sha256"]})

    units = []
    for c in collections:
        dependencies = list(db.execute("SELECT d.path,x.sha256 FROM dependency x JOIN document d ON d.id=x.document "
                                       "WHERE x.collection=?", (c["id"],)))
        reasons = differences(dependencies)
        profile_input = overlay.get("profiles", {}).get(c["unit_label"], {})
        if profile_input and profile_input != json.loads(c["recipe"]):
            reasons.append("configuração de PP alterada")
        if overlay.get("include_search_changed"):
            reasons.append("resolução de includes incerta")
        if not c["valid"]:
            state = "inválido"
        else:
            state = "desatualizado" if reasons else "histórico"
        units.append(dict(series=c["series"], unit=c["unit_label"], profile=c["profile_label"],
                          state=state, reasons=reasons, revision=c["input_revision"], manifesto="parcial"))
    layers = {}
    for row in db.execute("SELECT id,name,payload FROM fact WHERE kind='objeto' ORDER BY name"):
        deps = json.loads(row["payload"])["dependencies"]
        changed = differences(dict(path=path.removeprefix("<checkout>/"), sha256=meta["sha256"])
                              for path, meta in deps.items() if path.startswith("<checkout>/"))
        for c, status in zip(collections, units):
            if json.loads(c["metadata"]).get("object") == row["name"]:
                changed.extend(status["reasons"])
        layers[row["name"]] = sorted(set(changed))
    builds = []
    for b in db.execute("SELECT id,label,configuration FROM build ORDER BY label"):
        config = json.loads(b["configuration"])
        reasons = differences(db.execute("SELECT path,sha256 FROM build_dependency WHERE build=?", (b["id"],)))
        for c, status in zip(collections, units):
            if json.loads(c["metadata"]).get("object") in config["input_objects"] and status["reasons"]:
                reasons.extend(status["reasons"])
        if b["label"] in overlay.get("changed_links", ()):
            reasons.append("receita de link alterada")
        builds.append(dict(build=b["label"], state="inválido" if config["status"] else
                           ("desatualizado" if reasons else "histórico"), reasons=sorted(set(reasons))))
    return dict(collections=units, objects=layers, builds=builds)


def packet(db, fact, depth=1):
    row = db.execute("""
        SELECT f.*,e.path AS evidence_path,e.sha256 AS evidence_sha,e.schema_version
        FROM fact f JOIN evidence e ON e.id=f.evidence WHERE f.id=?""", (fact,)).fetchone()
    origin = [
        dict(path=s["path"], start=s["start"], end=s["end"], line=s["line"], column=s["column"],
             revision=s["sha256"], detail=json.loads(s["detail"]))
        for s in db.execute("""
        SELECT s.*,d.path,c.detail FROM contribution c LEFT JOIN site s ON s.id=c.site
        LEFT JOIN document d ON d.id=s.document WHERE c.fact=? ORDER BY c.ordinal""", (fact,))]
    result = dict(kind=row["kind"], name=row["name"], proof=row["proof"], order=row["native_order"],
                  origin=origin, evidence=dict(path=row["evidence_path"], sha256=row["evidence_sha"],
                                               schema=row["schema_version"], pointer=row["locator"]))
    payload = json.loads(row["payload"])
    for key in ("access", "access_gap", "category", "relation", "state", "count", "opcode", "macro",
                "object", "slot", "confirmed", "sequence", "expression", "elf_symbol", "relocation",
                "section", "offset", "pp_hex", "classification"):
        if key in payload:
            result[key] = payload[key]
    if depth:
        edges = {}
        for edge in db.execute("SELECT kind,target FROM edge WHERE source=? ORDER BY kind,ordinal", (fact,)):
            edges.setdefault(edge["kind"], []).append(packet(db, edge["target"], depth - 1))
        result["edges"] = edges
    return result


def records_at(db, collection, path, line, column):
    return db.execute("""
        SELECT f.id,min(s.start) AS physical FROM document d JOIN site s ON s.document=d.id
        JOIN contribution x ON x.site=s.id JOIN fact f ON f.id=x.fact
        WHERE f.collection=? AND (d.path=? OR substr(d.path,-length(?)-1)='/'||?)
        AND s.line=? AND (? IS NULL OR (s.column<=? AND ?<s.column+s.end-s.start))
        GROUP BY f.id ORDER BY physical,f.id""", (collection, path, path, path, line, column, column, column))


def query(db, unit, profile, series, mode, name=None, path=None, line=None, column=None,
          build=None, view="historical", revision=None):
    collections = context(db, unit, profile, series)
    if not collections:
        return {"status": "fora_de_cobertura", "matches": []}
    if revision is not None:
        collections = [c for c in collections if c["input_revision"] == revision]
        if not collections:
            return {"status": "revisão errada", "matches": []}
    statuses = freshness(db, context(db)) if view != "historical" else None
    current = {(c["series"], c["unit"], c["profile"], c["revision"]): c for c in statuses["collections"]} if statuses else {}
    matches = []
    for c in collections:
        identity = (c["series"], c["unit_label"], c["profile_label"], c["input_revision"])
        status = current.get(identity, {})
        scope = dict(series=identity[0], unit=identity[1], profile=identity[2], revision=identity[3],
                     collection="válida" if c["valid"] else "inválida",
                     freshness=status.get("state", "histórico"), reasons=status.get("reasons", []))
        result = dict(scope=scope, matches=[])
        matches.append(result)
        if not c["valid"]:
            result["status"] = "inválido"
            continue
        if view == "current" or scope["freshness"] == "desatualizado":
            result["status"] = "desatualizado" if status.get("reasons") else "manifesto incompleto"
            continue
        if mode == "at":
            hits = [r["id"] for r in records_at(db, c["id"], path or c["unit_label"], line, column)]
        elif mode == "uses":
            hits = [r[0] for r in db.execute("""
                SELECT a.id FROM fact d JOIN edge e ON e.target=d.id AND e.kind='declaração'
                JOIN fact a ON a.id=e.source WHERE d.collection=? AND d.name=? ORDER BY a.id""",
                                             (c["id"], name))]
        else:
            kind = {"method": "instalação emitida", "bridge": "entrada C gerada"}[mode]
            hits = [r[0] for r in db.execute("SELECT id FROM fact WHERE collection=? AND kind=? "
                                             "AND (? IS NULL OR name=?) ORDER BY id", (c["id"], kind, name, name))]
        for key in hits:
            entry = packet(db, key, depth=2)
            if entry["kind"] == "envio":
                entry["dynamic_target"] = None
            if mode == "bridge":
                entry["uses"] = [packet(db, r[0], depth=0) for r in db.execute(
                    "SELECT source FROM edge WHERE target=? AND kind='entrada C' ORDER BY source", (key,))]
                entry["selection"] = selected(db, key, build, statuses)
            result["matches"].append(entry)
        result["status"] = "observado" if hits else "sem observações no recorte"
        if mode == "at" and not hits and c["series"] == 11 and (path is None or path == c["unit_label"]):
            active = json.loads(c["metadata"]).get("pp_primary_lines")
            if active is not None and line not in active:
                other = db.execute("""
                    SELECT 1 FROM collection x JOIN fact f ON f.collection=x.id
                    JOIN contribution y ON y.fact=f.id JOIN site s ON s.id=y.site
                    JOIN unit u ON u.id=x.unit
                    WHERE x.unit=? AND x.evidence=? AND x.id!=? AND s.document=u.document AND s.line=?
                    AND EXISTS(SELECT 1 FROM dependency d WHERE d.collection=? AND d.document=s.document
                               AND d.sha256=s.sha256) LIMIT 1""",
                                   (c["unit"], c["evidence"], c["id"], line, c["id"])).fetchone()
                if other:
                    result["status"] = "inativo sob perfil comprovado"
    return dict(status="recorte", exhaustive=False, matches=matches)


def selected(db, key, build, statuses):
    if build == "@active":
        build, _ = scenario(db)
    if build is None:
        return dict(status="desconhecido", reason="build não informado")
    if statuses is not None and any(b["build"] == build and b["state"] == "desatualizado" for b in statuses["builds"]):
        return dict(status="desatualizado", build=build)
    row = db.execute("""
        SELECT s.provider,s.reason,s.locator,b.configuration FROM selection s JOIN build b ON b.id=s.build
        WHERE s.entry=? AND b.label=?""", (key, build)).fetchone()
    if row is None or row["provider"] is None:
        return dict(status="desconhecido", build=build, reason=row["reason"] if row else "entrada fora do build")
    provider = packet(db, row["provider"])
    name = db.execute("SELECT name FROM fact WHERE id=?", (key,)).fetchone()[0]
    config = json.loads(row["configuration"])
    claim = config["selected"][name]
    internal = [dict(symbol=symbol, evidence=record, pointer=f"{row['locator']}/selected/{symbol}")
                for symbol, record in config["selected"].items()
                if record["caller"] == claim["provider"]]
    return dict(status="confirmado", build=build, provider=provider, link=claim, internal_links=internal,
                execution=config.get("execution"), pointer=f"{row['locator']}/selected/{name}")


def original(db, series, pointer):
    candidates = list(db.execute("SELECT path,sha256,schema_version FROM evidence WHERE series=?", (series,)))
    if len(candidates) != 1:
        raise ValueError("publicação ausente ou ambígua")
    path, sha, schema = candidates[0]
    raw = (ROOT / path).read_bytes()
    if path.endswith(".gz"):
        raw = gzip.decompress(raw)
    if digest(raw) != sha:
        raise ValueError("evidência original divergente")
    value = json.loads(raw)
    if pointer and not pointer.startswith("/"):
        raise ValueError("localizador deve começar por /")
    for key in pointer.split("/")[1:]:
        key = key.replace("~1", "/").replace("~0", "~")
        value = value[int(key)] if isinstance(value, list) else value[key]
    return dict(path=path, sha256=sha, schema=schema, pointer=pointer, record=value)
