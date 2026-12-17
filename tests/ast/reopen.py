"""Incremental SQLite experiment. Stable flat include roots and one default profile."""
import argparse
from collections import defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
from time import perf_counter
import zlib

from bindings import Access
from disk_index import ROOT, configuration, fingerprint, lookup, symbol_rows
from messages import Messages, method_literals
from nominal_contracts import build, inspect, read
from project_symbols import Project, identifier_uses, nodes


def pack(data):
    return zlib.compress(json.dumps(data, separators=(",", ":")).encode(), 1)


def compile_unit(work, root, module, includes):
    inputs, links, events = {(root / module).resolve()}, defaultdict(set), []
    tree, types = read(work, root, module, (), inputs, includes, events,
                       lambda trace, locate: method_literals(trace, root, locate, links))
    accesses = [[e.owner.hex(), e.line, e.name.hex(), e.scope, e.slot, e.owner_slot,
                 e.declaration, e.kind.hex(), [str(e.span[0]), *e.span[1:]] if e.span else None]
                for e in events]
    return sorted(map(str, inputs)), pack([tree, types, accesses, [(k, sorted(v)) for k, v in links.items()],
                                          (work / "trace.hrb").read_bytes().hex()])


class Units:
    """Feed the same compiler pass to three independent project-wide resolvers."""
    def __init__(self):
        self.units = {}
        self.links = {}
        self.rebound = []

    def begin(self, *args):
        self.links.clear()

    def restore(self, module, inputs, data):
        tree, types, accesses, pairs, hrb = json.loads(zlib.decompress(data))
        events = [Access(module, bytes.fromhex(owner), line, bytes.fromhex(name), scope, slot,
                         owner_slot, decl, bytes.fromhex(kind), (Path(span[0]), *span[1:]) if span else None)
                  for owner, line, name, scope, slot, owner_slot, decl, kind, span in accesses]
        links = defaultdict(set, {tuple(k): set(map(tuple, v)) for k, v in pairs})
        inputs = set(map(Path, inputs))
        strings = [(s["file"], s["start"], s["end"]) for n in nodes(tree)
                   if (s := n.get("stringifiedFrom"))]
        self.units[(), module] = tree, events, bytes.fromhex(hrb), inputs, list(identifier_uses(tree)), strings
        self.units["messages", (), module] = tree, links, inputs
        self.units["nominal", (), module] = tree, types, inputs

    def load(self, key, parse, dependency_slot=3):
        return self.units[key]



def update(path, work, root, modules, includes=()):
    if path.parent in (root, *includes, ROOT / "include"):
        raise ValueError("keep database outside project")
    start = perf_counter()
    config = configuration(root, modules, includes, ((),))
    units, rebuilt, sources = Units(), [], set()
    existing = path.exists() and path.stat().st_size > 0
    compiler = fingerprint_file(work / "bindings")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if existing and db.execute("PRAGMA application_id").fetchone()[0] != 6201:
            raise ValueError("expected a stage 62 database")
        db.execute("PRAGMA application_id=6201")
        db.execute("CREATE TABLE IF NOT EXISTS hb_snapshot(manifest TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS units(module TEXT PRIMARY KEY,inputs TEXT,payload BLOB)")
        db.execute("CREATE TABLE IF NOT EXISTS symbols(module,name,owner,result,PRIMARY KEY(module,name,owner))")
        db.execute("CREATE TABLE IF NOT EXISTS semantic(kind,name,result,PRIMARY KEY(kind,name))")
        db.execute("CREATE TABLE IF NOT EXISTS probe(digest TEXT)")
        previous = db.execute("SELECT digest FROM probe").fetchone()
        row = db.execute("SELECT manifest FROM hb_snapshot").fetchone()
        current = fingerprint(root, includes, [])
        reuse = False
        if row:
            prior, files, old = json.loads(row[0])
            reuse = previous == (compiler,) and prior == config and current["entries"] == old["entries"] and all(
                old["hashes"].get(f) == digest for f, digest in current["hashes"].items()
                if not f.endswith(".hbx"))
            if reuse:
                for f in files:
                    if Path(f).is_file() and f not in current["hashes"]:
                        current["hashes"][f] = fingerprint_file(Path(f))
                if current == old:
                    return {"rebuilt": [], "unchanged": True, "ms": round(1000*(perf_counter()-start), 2)}
        if not reuse:
            db.execute("DELETE FROM units")
        for module in modules:
            saved = db.execute("SELECT inputs,payload FROM units WHERE module=?", (module,)).fetchone()
            if saved:
                inputs = json.loads(saved[0])
            if saved and all(current["hashes"].get(f) == old["hashes"][f] for f in inputs):
                payload = saved[1]
            else:
                inputs, payload = compile_unit(work, root, module, includes)
                db.execute("INSERT OR REPLACE INTO units VALUES (?,?,?)", (module, json.dumps(inputs), payload))
                rebuilt.append(module)
            sources.update(inputs)
            units.restore(module, inputs, payload)

        project = Project(work, root, modules, [()], includes, cache=units)
        messages = Messages(work, root, modules, includes, cache=units)
        contracts = inspect(work, root, modules, cache=units)
        names = {n for _, n in messages.members} | {s["selector"] for s in messages.sends if s["selector"]}
        names.update(s["selector"] for s in messages.signatures)
        names.update(n[1:] for n in list(names) if n.startswith("_"))
        # Compute global answers, replace only changed rows and remove vanished keys.
        def sync(table, keys, rows):
            old_keys = set(db.execute(f"SELECT {keys} FROM {table}"))
            fields = keys.split(",")
            for row in rows:
                old_keys.discard(row[:-1])
                marks = ",".join("?" for _ in row)
                db.execute(f"INSERT INTO {table} VALUES ({marks}) ON CONFLICT({keys}) "
                           "DO UPDATE SET result=excluded.result WHERE result != excluded.result", row)
            where = " AND ".join(f"{k}=?" for k in fields)
            db.executemany(f"DELETE FROM {table} WHERE {where}", old_keys)

        before = db.total_changes
        sync("symbols", "module,name,owner", symbol_rows(project))
        sync("semantic", "kind,name", [("contracts", "", pack(contracts))] +
             [("method", n, pack(messages.find(n))) for n in sorted(names)])
        changed = db.total_changes - before
        db.execute("DELETE FROM probe")
        db.execute("INSERT INTO probe VALUES (?)", (compiler,))
        db.execute("DELETE FROM hb_snapshot")
        meta = [config, sorted(sources), fingerprint(root, includes, sources)]
        db.execute("INSERT INTO hb_snapshot VALUES (?)", (json.dumps(meta),))
    return {"rebuilt": rebuilt, "changed_rows": changed, "ms": round(1000*(perf_counter()-start), 2), "bytes": path.stat().st_size}


def fingerprint_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("-I", action="append", type=Path, default=[])
    parser.add_argument("--probe", type=Path, help="trusted bindings executable built with --nominal")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--update", action="store_true")
    action.add_argument("--method")
    action.add_argument("--contracts", action="store_true")
    action.add_argument("--find", nargs=2)
    args = parser.parse_args()
    db, root = args.database.resolve(), args.root.resolve()
    includes = [p.resolve() for p in args.I]
    if args.update:
        with tempfile.TemporaryDirectory() as tmp:
            if args.probe:
                (Path(tmp) / "bindings").symlink_to(args.probe.resolve(strict=True))
            else:
                build(Path(tmp))
            report = update(db, Path(tmp), root, args.modules, includes)
    elif args.find:
        report = lookup(db, root, args.modules, *args.find, includes=includes)
    else:
        report = lookup(db, root, args.modules, "", args.method or "", includes=includes,
                        semantic="method" if args.method else "contracts")
    print(json.dumps(report, indent=2))
