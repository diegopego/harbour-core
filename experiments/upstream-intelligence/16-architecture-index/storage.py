"""Persistência e coordenadas do contrato v1."""
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def digest(raw):
    return sha256(raw).hexdigest()


def seal(value):
    return digest(canonical(value).encode())


def connect(path, create=False):
    if create:
        db = sqlite3.connect(path)
    else:
        db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=rw", uri=True)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA temp_store = MEMORY")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version == 0 and create:
        db.executescript((LAB / "schema.sql").read_text())
    elif version != 1:
        db.close()
        raise ValueError("esquema incompatível")
    return db


def document(db, identity, path, meta, generator=None):
    db.execute("INSERT OR IGNORE INTO document(identity,path,generator) VALUES(?,?,?)",
               (identity, path, generator))
    key = db.execute("SELECT id FROM document WHERE identity=?", (identity,)).fetchone()[0]
    db.execute("INSERT OR IGNORE INTO revision VALUES(?,?,?,?)",
               (key, meta["sha256"], meta["bytes"], meta.get("encoding", "bytes")))
    if db.execute("SELECT size FROM revision WHERE document=? AND sha256=?",
                  (key, meta["sha256"])).fetchone()[0] != meta["bytes"]:
        raise ValueError("tamanho divergente na mesma revisão")
    return key


class Writer:
    def __init__(self, db, evidence, collection=None, paths=None):
        self.db = db
        self.evidence = evidence
        self.collection = collection
        self.paths = paths or {}
        self.keys = {}

    def fact(self, kind, key, pointer, record, name=None, proof="confirmado", order=None, origin=None):
        cursor = self.db.execute(
            "INSERT INTO fact(evidence,collection,kind,name,locator,proof,native_order,payload) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (self.evidence, self.collection, kind, name, pointer, proof, order, canonical(record)))
        identity = (kind, str(key))
        if identity in self.keys:
            raise ValueError(f"identidade repetida na coleta: {identity}")
        self.keys[identity] = cursor.lastrowid
        own_origin = record.get("origin") if origin is None else None
        origin = own_origin if origin is None else origin
        for ordinal, part in enumerate(parts(origin)):
            point = part.get("origin")
            site = self.site(point) if point else None
            self.db.execute("INSERT INTO contribution VALUES(?,?,?,?)",
                            (cursor.lastrowid, ordinal, site, canonical(part)))
        if own_origin and own_origin.get("sequence") is not None:
            token_key = (own_origin["sequence"], seal(own_origin))
            token_id = self.keys.get(("token expandido", str(token_key)))
            if token_id is None:
                token_id = self.fact("token expandido", token_key, pointer + "/origin",
                                     own_origin, own_origin.get("lexer_name"), origin=own_origin)
            self.link(cursor.lastrowid, "token expandido", token_id)
        return cursor.lastrowid

    def site(self, point):
        doc, rev, size, raw = self.paths[point["path"]]
        start, end = point["range"]
        line, column = point.get("line"), point.get("column")
        if not 0 <= start < end <= size or point.get("sha256", rev) != rev:
            raise ValueError(f"intervalo ou revisão inválidos: {point}")
        if raw is not None:
            expected = (raw.count(b"\n", 0, start) + 1, start - raw.rfind(b"\n", 0, start))
            if (line not in (None, expected[0]) or column not in (None, expected[1])
                    or ("hex" in point and raw[start:end] != bytes.fromhex(point["hex"]))):
                raise ValueError(f"coordenadas incompatíveis: {point}")
            line, column = expected
        self.db.execute("INSERT OR IGNORE INTO site(document,sha256,start,end,line,column) VALUES(?,?,?,?,?,?)",
                        (doc, rev, start, end, line, column))
        return self.db.execute("SELECT id FROM site WHERE document=? AND sha256=? AND start=? AND end=?",
                               (doc, rev, start, end)).fetchone()[0]

    def lookup(self, kind, key):
        return self.keys[kind, str(key)]

    def link(self, source, kind, target, ordinal=0):
        self.db.execute("INSERT INTO edge VALUES(?,?,?,?)", (source, kind, ordinal, target))


def parts(origin):
    if not origin:
        return ()
    if "fragments" in origin:
        return origin["fragments"]
    return [dict(origin=part, pp_range=part.get("pp_range"), root=part.get("root"), chain=part.get("chain"))
            for part in origin.get("sites", ())]
