"""Preview by default. Use --apply PLAN_ID to commit an inspected preview on Linux."""
import argparse
from collections import defaultdict
from contextlib import closing
from dataclasses import replace
from functools import lru_cache
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile

from argument_contracts import parameters
from adt_symbols import DataSymbols
from disk_index import configuration, fingerprint, lookup, StaleIndex
from messages import Messages
import hbp_profile
from nominal_contracts import build, inspect
from project_symbols import Project, origin, identifier_uses, nodes
from reopen import Units, compile_unit, fingerprint_file, update
from selector_plan import plan
import refactor_journal as journal


def snapshot(database, work, root, modules, includes, profile):
    """Read one consistent, validated generation. Do not update an editor's index."""
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        config, sources, expected = json.loads(db.execute("SELECT manifest FROM hb_snapshot").fetchone()[0])
        if (config != configuration(root, modules, includes, ((),), profile) or
                db.execute("SELECT digest FROM probe").fetchone() != (fingerprint_file(work / "bindings"),)):
            raise StaleIndex("configuration or probe changed, run reopen.py --update")
        if fingerprint(root, includes, sources) != expected:
            raise StaleIndex("sources changed, run reopen.py --update")
        rows = {m: (json.loads(paths), data) for m, paths, data in db.execute("SELECT * FROM units")}
        if set(rows) != set(modules):
            raise StaleIndex("missing compiler units")
        return rows


def relocate(units, module, previous, root):
    """Move unchanged physical paths to the verification copy. AST locations are relative."""
    def move(p):
        return root / p.relative_to(previous.project.root) if p.is_relative_to(previous.project.root) else p

    @lru_cache(None)
    def filename(file):
        return os.path.relpath(move((previous.project.root / file).resolve()), root)

    def location(loc):
        return filename(loc[0]), *loc[1:]

    def remap(value):
        if isinstance(value, list):
            return [remap(v) for v in value]
        if isinstance(value, dict):
            result = {k: remap(v) for k, v in value.items()}
            if "file" in value and "start" in value and "end" in value:
                result["file"] = filename(value["file"])
            return result
        return value

    key = (), module
    tree, events, hrb, inputs, uses, strings = previous.units.units[key]
    paths = {move(p) for p in inputs}
    events = [replace(e, span=(move(e.span[0]), *e.span[1:])) if e.span else e for e in events]
    _, links, _ = previous.units.units["messages", (), module]
    _, types, _ = previous.units.units["nominal", (), module]
    if any(not p.is_relative_to(previous.project.root) for p in inputs):
        tree, types = remap(tree), remap(types)
        uses = list(identifier_uses(tree))
        strings = [location(loc) for loc in strings]
        links = defaultdict(set, {location(k): {location(v) for v in values} for k, values in links.items()})
    units.adt[module] = previous.units.adt[module]
    units.units[key] = tree, events, hrb, paths, uses, strings
    units.units["messages", (), module] = tree, links, paths
    units.units["nominal", (), module] = tree, types, paths


class Index:
    def __init__(self, work, root, modules, includes, saved=None, previous=None, changed=(), options=()):
        if previous:
            options = hbp_profile.relocate(previous.project.options, previous.project.root, root)
        self.units = units = Units()
        self.compiled = []
        for module in modules:
            if module.startswith("-") or Path(module).is_absolute() or Path(module).suffix.lower() != ".prg":
                raise ValueError("expected project-relative PRG")
            (root / module).resolve(strict=True).relative_to(root)
            if saved is not None:
                units.restore(module, *saved[module])
            elif previous and previous.units.units[(), module][3].isdisjoint(changed):
                relocate(units, module, previous, root)
            else:
                units.restore(module, *compile_unit(work, root, module, includes, options))
                self.compiled.append(module)
        self.data = DataSymbols(units.adt)
        self.project = Project(work, root, modules, [()], includes, cache=units, options=options)
        self.messages = Messages(work, root, modules, includes, cache=units)
        self.contracts = inspect(work, root, modules, cache=units)

    def sites(self, kind, owner, old, new, reverse=False):
        review = []
        if kind == "function":
            result = self.project.find(owner, old)
            if not reverse:
                self.project.preview(owner, old, new)
            elif result["definitions"] != 1 or result["sharedOrigins"] or old.upper() in self.project.missing:
                raise ValueError("ambiguous candidate")
            review.extend(dict(reason="regenerate-hbx", **r) for r in result["exports"])
            sites = {origin(r["source"]) for r in result["references"]}
        elif kind in ("local", "parameter"):
            module, routine = owner
            result = self.project.find(module, old, routine)
            if result["sharedOrigins"] or result["definitions"] != 1:
                raise ValueError("ambiguous lexical origin")
            tree, events = self.units.units[(), module][:2]
            functions = [fn for fn in tree["children"] if fn["kind"] == "Routine"
                         and fn["name"]["value"].upper() == routine.upper()]
            if len(functions) != 1:
                raise ValueError("unknown or ambiguous routine")
            formals = {t["value"].upper() for t, _ in parameters(functions[0])}
            if (old.upper() in formals) != (kind == "parameter"):
                raise ValueError("wrong lexical declaration kind")
            if not reverse and any(e.symbol and e.owner.decode() == routine.upper() and
                                   e.name == new.upper().encode() for e in events):
                raise ValueError("occupied lexical destination")
            sites = {origin(r["source"]) for r in result["references"]}
        elif kind == "method":
            result = plan(self.messages, self.project.root, [owner], old, new)
            if result["conflicts"]:
                raise ValueError(("method conflicts", result["conflicts"]))
            review.extend(result["review"])
            sites = {origin(r) for r in result["proposals"]}
        elif kind in ("variant", "union", "record", "field"):
            sites, review = self.data.sites(kind, owner, old, new)
        elif kind == "type":
            types = self.contracts["types"]
            matches = [t for t in types if t["name"] == old.upper() and t["source"]["file"] == owner]
            if len(matches) != 1 or any(t["name"] == new.upper() for t in types):
                raise ValueError("unknown, ambiguous or occupied type")
            target = matches[0]
            refs = [r for r in self.contracts["references"] if r["declaration"] == target["source"]]
            sites = {origin(target["source"])} | {origin(r["source"]) for r in refs}
            if "errorId" not in target and any(r["role"] == "validate" for r in refs):
                review.append(dict(reason="break-value-changes", before=old, after=new))
        else:
            raise ValueError("unknown operation")
        if not sites or None in sites:
            raise ValueError("missing physical origins")
        return sites, review


def destination_owner(owner, operations):
    module, routine = owner
    for kind, target, old, new in operations:
        if kind == "function" and target == module and old.upper() == routine.upper():
            return module, new
        if kind == "method" and routine.upper() == (target + "_" + old).upper():
            return module, target + "_" + new
    return owner


def preview(work, root, modules, operations, includes=(), database=None, profile=None):
    if not operations:
        raise ValueError("at least one rename required")
    saved = snapshot(database, work, root, modules, includes, profile) if database else None
    before = Index(work, root, modules, includes, saved=saved, options=profile.options if profile else ())
    del saved
    edits = defaultdict(list)
    review, destinations, stable = [], set(), set()
    for i, (kind, owner, old, new) in enumerate(operations):
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,62}", new) or old.upper() == new.upper():
            raise ValueError("invalid replacement")
        if kind in ("local", "parameter"):
            namespace = ("lexical", owner[0], owner[1].upper(), new.upper())
        else:
            namespace = (kind, owner.upper() if kind in ("method", "variant", "field") else "", new.upper())
        if namespace in destinations:
            raise ValueError("duplicate destination")
        destinations.add(namespace)
        sites, notes = before.sites(kind, owner, old, new)
        if kind in ("record", "union", "field", "variant") and not notes:
            stable.add(i)
        review.extend(dict(note, operation=i) for note in notes)
        for file, start, end in sites:
            edits[file].append((start, end, i))

    changes, digests, patch = {}, {}, []
    expected = [set() for _ in operations]
    for file in sorted(edits):
        path = (root / file).resolve(strict=True)
        path.relative_to(root)
        if path.suffix.lower() not in (".prg", ".ch"):
            raise ValueError("outside PRG/CH scope")
        raw = path.read_bytes()
        digests[file] = hashlib.sha256(raw).hexdigest()
        cursor, data = 0, bytearray()
        for start, end, i in sorted(edits[file]):
            _, _, old, new = operations[i]
            if start < cursor or raw[start:end].upper() != old.upper().encode():
                raise ValueError("overlap or unexpected spelling")
            data.extend(raw[cursor:start])
            expected[i].add((file, len(data), len(data) + len(new)))
            data.extend(new.encode())
            cursor = end
        data.extend(raw[cursor:])
        changes[file] = bytes(data)
        patch.extend(difflib.diff_bytes(difflib.unified_diff, raw.splitlines(True),
                     changes[file].splitlines(True), ("a/" + file).encode(), ("b/" + file).encode()))

    with tempfile.TemporaryDirectory(dir=work) as tmp:
        candidate = Path(tmp)
        for p in before.project.sources | set(root.glob("*.hbx")):
            if p.is_relative_to(root):
                rel = p.relative_to(root)
                (candidate / rel).parent.mkdir(parents=True, exist_ok=True)
                (candidate / rel).write_bytes(changes.get(str(rel), p.read_bytes()))
        paths = [candidate / p.relative_to(root) if p.is_relative_to(root) else p for p in includes]
        changed = {(root / file).resolve() for file in changes}
        lexical = {i for i, op in enumerate(operations) if op[0] in ("local", "parameter")}
        invariant = lexical | stable
        if invariant and len(invariant) != len(operations):
            # Isolate bytecode-preserving edits before checking the combined candidate's symbol changes.
            local_files = set()
            for file, spans in edits.items():
                data = (root / file).read_bytes()
                for start, end, i in sorted(spans, reverse=True):
                    if i in invariant:
                        local_files.add((root / file).resolve())
                        data = data[:start] + operations[i][3].encode() + data[end:]
                (candidate / file).write_bytes(data)
            isolated = Index(work, candidate, modules, paths, previous=before, changed=local_files)
            if isolated.project.hrb != before.project.hrb:
                raise ValueError("rename changed bytecode")
            for file, data in changes.items():
                (candidate / file).write_bytes(data)
        after = Index(work, candidate, modules, paths, previous=before, changed=changed)
        if len(invariant) == len(operations) and after.project.hrb != before.project.hrb:
            raise ValueError("rename changed bytecode")
        for i, (kind, owner, old, new) in enumerate(operations):
            if i in lexical:
                owner = destination_owner(owner, operations)
            elif kind in ("variant", "field"):
                parts = owner.split(".")
                for what, scope, source, dest in operations:
                    if what in ("union", "record") and source.upper() == owner.split(".")[0].upper():
                        parts[0] = dest
                    if (what == "variant" and len(parts) == 2 and
                            owner.upper() == (scope + "." + source).upper()):
                        parts[1] = dest
                owner = ".".join(parts)
            if kind == "field" and i not in stable:
                # Generated projections should have changed. Surface surviving literal
                # subscripts without guessing the runtime type of their receiver.
                for module in modules:
                    for node in nodes(after.units.units[(), module][0]):
                        if node.get("kind") == "IndexList" and any(
                                t.get("kind") == "String" and t.get("value", "").upper() == old.upper()
                                for t in node["children"]):
                            review.append(dict(operation=i, reason="untyped-subscript",
                                               module=module, key=old))
            actual, warnings = after.sites(kind, owner, new, old, reverse=True)
            if i in stable and warnings:
                raise ValueError("lost STORAGE mapping")
            if actual != expected[i]:
                raise ValueError(("changed binding or unexpected capture", kind, new))
        if after.contracts["issues"] or before.contracts["issues"]:
            review.append(dict(reason="contract-diagnostics", before=before.contracts["issues"],
                               after=after.contracts["issues"]))
    report = dict(previewOnly=True, storageVerified=sorted(stable), incomplete=True, operations=operations, review=review,
                  indexed=database is not None, candidateModules=after.compiled,
                  sha256=digests, sites=sum(map(len, expected)),
                  patch=b"".join(patch).decode("utf-8", errors="backslashreplace"))
    if profile:
        report["profile"] = profile.describe()
    inputs = before.project.sources | set(root.glob("*.hbx")) | set(root.glob("*.hbp"))
    report["inputs"] = journal.digest(journal.encode([profile.signature() if profile else None, list(modules), list(map(str, includes)),
                       [(str(p), fingerprint_file(p)) for p in sorted(inputs)]]))
    report["planId"] = journal.digest(journal.receipt(root, report, changes))
    return report, changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="*")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--apply", metavar="PLAN_ID")
    action.add_argument("--undo", metavar="PLAN_ID")
    action.add_argument("--profile", action="store_true", help="show resolved hbmk2 profile")
    action.add_argument("--update", action="store_true", help="refresh --index")
    action.add_argument("--references", metavar="NAME", help="find indexed routine references")
    parser.add_argument("--module", help="defining PRG for --references")
    parser.add_argument("-I", type=Path, action="append", default=[])
    parser.add_argument("--probe", type=Path, help="trusted bindings built with --nominal")
    parser.add_argument("--index", type=Path, help="validated reopen.py SQLite database")
    for kind in ("local", "parameter"):
        parser.add_argument("--" + kind, nargs=4, action="append", default=[],
                            metavar=("MODULE", "ROUTINE", "OLD", "NEW"))
    kinds = ("function", "method", "type", "variant", "union", "record", "field")
    for kind in kinds:
        parser.add_argument("--" + kind, nargs=3, action="append", default=[], metavar=("OWNER", "OLD", "NEW"))
    args = parser.parse_args()
    ops = [(kind, *op) for kind in kinds for op in getattr(args, kind)]
    ops.extend((kind, (m, fn), old, new) for kind in ("local", "parameter")
               for m, fn, old, new in getattr(args, kind))
    manifest = args.project.suffix.lower() == ".hbp"
    root = args.project.resolve().parent if manifest else args.project.resolve()
    if args.undo:
        if args.modules or ops:
            parser.error("--undo takes only the project and plan ID")
        try:
            print(json.dumps(journal.undo(root, args.undo), indent=2))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        parser.exit()
    if (args.profile or args.update or args.references) and ops:
        parser.error("choose a query or a rename")
    if (args.update or args.references) and not args.index:
        parser.error("--update and --references require --index PATH")
    if args.module and not args.references:
        parser.error("--module requires --references")
    if manifest and (args.modules or args.I):
        parser.error("the HBP supplies modules and include paths")
    if not manifest and (not args.modules or args.profile):
        parser.error("provide an HBP or an explicit project directory and modules")
    try:
        interrupted = journal.pending(root / ".hbref")
        if interrupted is not None:
            parser.error("unfinished operation, use --undo " + interrupted)
        profile = hbp_profile.discover(args.project) if manifest else None
        if args.profile:
            print(json.dumps(profile.describe(), indent=2))
            parser.exit()
        modules = profile.modules if profile else args.modules
        includes = profile.includes if profile else [p.resolve() for p in args.I]
        database = args.index.resolve() if args.index else None
        if args.references:
            result = lookup(database, root, modules, args.module, args.references,
                            includes=includes, profile=profile)
            if profile:
                result["profile"] = profile.describe()
        else:
            with tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp).resolve()
                if args.probe:
                    (work / "bindings").symlink_to(args.probe.resolve(strict=True))
                else:
                    build(work)
                if args.update:
                    result = update(database, work, root, modules, includes, profile)
                else:
                    result, edits = preview(work, root, modules, ops, includes, database, profile)
                    if args.apply:
                        result = journal.apply(root, result, edits, args.apply)
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, RuntimeError, sqlite3.Error, subprocess.SubprocessError) as exc:
        parser.error(str(exc)[:1000])
