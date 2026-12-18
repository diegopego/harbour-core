"""Read-only routine/local searches on a validated project snapshot. Linux/GCC."""
import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import zlib

from project_symbols import ROOT, Project, build

VERSION = 1


class StaleIndex(ValueError):
    pass


def configuration(root, modules, includes, profiles, profile=None):
    return [VERSION, str(root), list(modules), list(map(str, includes)), list(map(list, profiles)),
            os.getenv("INCLUDE"), os.getenv("HARBOUR"), os.getenv("CLIPPER"), profile.signature() if profile else None]


def fingerprint(root, includes, sources):
    # Same flat, stable include environment as ModuleCache. Detect shadowing additions.
    folders = [root, *includes, ROOT / "include"]
    files = set(map(Path, sources)) | set(root.glob("*.hbx")) | set(root.glob("*.hbp"))
    files.update(Path(__file__).parent.glob("*.py"))
    files.add(ROOT / "bin/linux/gcc/harbour")
    return dict(entries=[sorted(os.listdir(p)) for p in folders],
                hashes={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files})


def symbol_rows(project):
    locals_by_owner = Counter(key[:3] for key in project.refs if len(key) > 2)
    for key in project.refs:
        module, owner, name = key[:3] if len(key) > 2 else (key[0], "", key[1])
        if locals_by_owner[key[:3]] > 1:
            result = {"error": "unknown or ambiguous local"}
        else:
            try:
                result = project._report(key)
            except ValueError as exc:
                result = {"error": str(exc)}
        payload = zlib.compress(json.dumps(result, separators=(",", ":")).encode(), 1)
        yield module, name, owner, payload


def create(path, work, root, modules, includes=(), profiles=((),)):
    if path.parent in (root, *includes, ROOT / "include"):
        raise ValueError("store the index outside source and include directories")
    if path.exists():
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            db.execute("SELECT manifest FROM hb_snapshot").fetchone()
    project = Project(work, root, modules, profiles, includes)
    sources = sorted(map(str, project.sources))
    meta = [configuration(root, modules, includes, profiles), sources, fingerprint(root, includes, sources)]
    with tempfile.TemporaryDirectory(dir=path.parent) as staging:
        temp = Path(staging) / "snapshot.sqlite"
        with closing(sqlite3.connect(temp)) as db, db:
            db.execute("CREATE TABLE hb_snapshot(manifest TEXT)")
            db.execute("INSERT INTO hb_snapshot VALUES (?)", (json.dumps(meta),))
            db.execute("""CREATE TABLE symbols(module TEXT, name TEXT, owner TEXT, result BLOB,
                          PRIMARY KEY(module,name,owner)) WITHOUT ROWID""")
            db.executemany("INSERT OR IGNORE INTO symbols VALUES (?,?,?,?)", symbol_rows(project))
        os.replace(temp, path)
    return project


def lookup(path, root, modules, module, name, owner=None, includes=(), profiles=((),), semantic=None, profile=None):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        config, sources, expected = json.loads(db.execute("SELECT manifest FROM hb_snapshot").fetchone()[0])
        if config != configuration(root, modules, includes, profiles, profile):
            raise StaleIndex("project configuration changed")
        try:
            valid = fingerprint(root, includes, sources) == expected
        except FileNotFoundError:
            valid = False
        if not valid:
            raise StaleIndex("project inputs changed")
        if module is None and not semantic:
            candidates = [r[0] for r in db.execute(
                "SELECT module FROM symbols WHERE name=? AND owner='' ORDER BY module",
                (name.upper(),))]
            if len(candidates) != 1:
                raise ValueError("unknown routine" if not candidates else
                                 "choose --module from " + str(candidates))
            module = candidates[0]
        if semantic:
            row = db.execute("SELECT result FROM semantic WHERE kind=? AND name=?",
                             (semantic, name.upper())).fetchone()
        else:
            row = db.execute("SELECT result FROM symbols WHERE module=? AND name=? AND owner=?",
                             (module, name.upper(), (owner or "").upper())).fetchone()
        if not row:
            raise ValueError("unknown symbol")
        result = json.loads(zlib.decompress(row[0]))
        if "error" in result:
            raise ValueError(result["error"])
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("-I", action="append", type=Path, default=[])
    parser.add_argument("--owner")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--create", action="store_true")
    action.add_argument("--find", nargs=2)
    args = parser.parse_args()
    path, root = args.database.resolve(), args.root.resolve()
    includes = [p.resolve() for p in args.I]
    try:
        if args.create:
            with tempfile.TemporaryDirectory() as tmp:
                build(Path(tmp))
                create(path, Path(tmp), root, args.modules, includes)
        else:
            print(json.dumps(lookup(path, root, args.modules, *args.find, args.owner, includes), indent=2))
    except (ValueError, sqlite3.Error, OSError) as error:
        parser.error(str(error))
