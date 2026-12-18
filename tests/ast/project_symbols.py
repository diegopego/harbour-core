"""Experimental source index. Always return a preview, never write the project."""
import argparse
from collections import defaultdict
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from hbp_profile import relocate
from bindings import resolve
from routines import Routines
from hrb_check import normalized
from syntax_tree import nodes

ROOT = Path(__file__).resolve().parents[2]


def build(work):
    subprocess.run(["sh", "tests/ast/build-probe.sh", work], cwd=ROOT, check=True)


def origin(src):
    return (src["file"], src["start"], src["end"]) if src else None


def identifier_uses(root, role="other"):
    """Visit identifiers once, preserving non-call uses of a shared PP token."""
    if isinstance(root, list):
        for child in root:
            yield from identifier_uses(child, role)
    elif isinstance(root, dict):
        kind = root.get("kind")
        if kind in ("Identifier", "DOIDENT"):
            yield root, "do" if kind == "DOIDENT" else role
        elif kind == "FunRef":
            yield from identifier_uses(root["children"], "address")
        elif kind == "Call":
            yield from identifier_uses(root["callee"], "address" if role == "address" else "call")
            yield from identifier_uses(root["arguments"])
        elif kind == "Routine":
            yield root["name"], "definition"
            yield from identifier_uses(root["parameters"])
            yield from identifier_uses(root["body"])
        elif kind == "Declaration" and "children" in root:
            parts = root["children"]
            # ClassInfo declarations belong to a separate namespace.
            if (len(parts) >= 2 and parts[0]["kind"] == "DECLARE" and
                    not any(p["kind"] == "ClassInfo" for p in parts)):
                yield parts[1], "signature"
                yield from identifier_uses(parts[2:])
            else:
                yield from identifier_uses(parts)
        else:
            for child in root.values():
                yield from identifier_uses(child)


class ModuleCache:
    """One editor session, stable toolchain/environment, flat include roots, no concurrent writes."""
    def __init__(self):
        self.entries = {}
        self.links = {}
        self.context = None

    def begin(self, work, root, includes):
        # New files can shadow an include even when every old input is unchanged.
        dirs = (root, *includes, ROOT / "include")
        context = (work, tuple((p, frozenset(os.listdir(p))) for p in dirs))
        if context != self.context:
            self.entries.clear()
            self.links.clear()
            self.context = context
        self.digests = {}
        self.rebuilt = []
        self.rebound = []

    def digest(self, path):
        if path not in self.digests:
            self.digests[path] = hashlib.sha256(path.read_bytes()).digest()
        return self.digests[path]

    def load(self, key, parse, dependency_slot=3):
        if key in self.entries:
            unit, inputs = self.entries[key]
            if all(p.is_file() and self.digest(p) == digest for p, digest in inputs.items()):
                return unit
        self.links.pop(key, None)
        self.rebuilt.append(key)
        unit = parse()
        self.entries[key] = unit, {p: self.digest(p) for p in unit[dependency_slot]}
        return unit


class Project:
    def __init__(self, work, root, modules, profiles, includes=(), cache=None, options=()):
        if cache is not None:
            cache.begin(work, root, includes)
        for module in modules:
            path = Path(module)
            if (path.is_absolute() or module.startswith("-") or path.suffix.lower() != ".prg"
                    or not (root / path).resolve(strict=True).is_relative_to(root)):
                raise ValueError("expected a project-relative PRG: " + module)
        self.root = root
        self.refs = defaultdict(list)
        self.owners = defaultdict(set)
        self.names = set()
        self.missing = set()
        self.work = work
        self.includes = includes
        self.options = options
        self.sources = set()
        self.hrb = {}
        self.data = {}
        self.exports = defaultdict(list)
        self.public = set()
        # Generated, single-name DYNAMIC lines only. Never treat the HBX as editable PRG.
        for hbx in sorted(root.glob("*.hbx")) if modules else ():
            for line, raw in enumerate(hbx.read_bytes().splitlines(), 1):
                match = re.fullmatch(rb"\s*DYNAMIC\s+(\w+)\s*", raw, re.I)
                if match:
                    self.exports[match[1].decode().upper()].append(dict(file=hbx.name, line=line))
        for flags in profiles:
            trees, events, uses, strings = {}, {}, {}, {}
            for module in modules:
                def parse():
                    tree, inputs = {}, {(root / module).resolve()}
                    events = resolve(work, root, module, flags, ROOT / "include",
                                     ROOT / "bin/linux/gcc/harbour", tree=tree,
                                     extra=includes, options=options or ("-n", "-w0", "-m"), included=inputs)
                    # Preserve token identity for definition checks. Rebind against all current routines.
                    strings = [origin(n["stringifiedFrom"]) for n in nodes(tree) if "stringifiedFrom" in n]
                    return tree, events, (work / "trace.hrb").read_bytes(), inputs, list(identifier_uses(tree)), strings

                key = flags, module
                unit = cache.load(key, parse) if cache is not None else parse()
                trees[module], events[module], self.hrb[key], inputs, uses[module], strings[module] = unit
                self.sources.update(inputs)
            routines = Routines(trees)
            for name, definitions in routines.public.items():
                self.public.update((m, name) for m, _ in definitions)
            for module in modules:
                args = (module, flags, routines, events[module], uses[module], strings[module])
                if cache is None:
                    self._bind(*args)
                    continue
                key = flags, module
                # Include unknown names so a newly introduced definition rebinds old callers.
                if key in cache.links:
                    names, old, part = cache.links[key]
                else:
                    names = sorted({t["value"].upper() for t, role in uses[module] if role != "other"})
                    old = None
                targets = [tuple(m for m, _ in routines.lookup(module, n)) for n in names]
                if old != targets:
                    cache.rebound.append(key)
                    part = Project(work, root, (), (), includes)
                    part._bind(*args)
                    cache.links[key] = names, targets, part
                for symbol, refs in part.refs.items():
                    self.refs[symbol].extend(refs)
                for loc, owners in part.owners.items():
                    self.owners[loc].update(owners)
                self.names.update(part.names)
                self.missing.update(part.missing)
                self.data.update(part.data)

    def _bind(self, module, flags, routines, events, uses, strings):
        # Local storage slots belong to their lexical owner, including captures.
        local = set()
        for e in events:
            if not e.symbol or not e.span:
                continue
            file, a, b = e.span
            loc = os.path.relpath(file, self.root), a, b
            key = (module, e.owner.decode(), e.name.decode(), e.owner_slot, e.declaration)
            if (loc, key) in local:
                continue
            local.add((loc, key))
            role = "definition" if e.kind == b"decl" else "capture" if e.slot < 0 else "use"
            self.add(key, flags, module, role, dict(file=loc[0], start=a, end=b))
        local_sites = {loc for loc, key in local}
        for token, role in uses:
            name = token.get("value", "").upper()
            src = token.get("source")
            loc = origin(src)
            self.names.add(name)
            if role == "other":
                if loc and loc not in local_sites:
                    self.owners[loc].add(None)
                continue
            choices = routines.lookup(module, name)
            if len(choices) != 1:
                if loc:
                    self.owners[loc].add(None)
                if choices:
                    self.missing.add(name)
                continue
            target, fn = choices[0]
            if not src or (role == "definition" and fn["name"] is not token):
                self.missing.add(name)
            self.add((target, name), flags, module, role, src)
        for loc in strings:
            self.owners[loc].add(None)

    def add(self, key, profile, module, role, src):
        loc = origin(src)
        if loc:
            self.owners[loc].add(key)
            file, start, _ = loc
            if file not in self.data:
                self.data[file] = (self.root / file).read_bytes()
            before = self.data[file][:start]
            src = dict(src, line=1 + before.count(b"\n"), byteColumn=start - before.rfind(b"\n"))
        self.refs[key].append(dict(module=module, defines=profile, role=role, source=src))

    def find(self, module, name, owner=None):
        if owner:
            keys = [k for k in self.refs if k[:3] == (module, owner.upper(), name.upper())]
            if len(keys) != 1:
                raise ValueError("unknown or ambiguous local")
            key = keys[0]
        else:
            key = (module, name.upper())
        return self._report(key)

    def _report(self, key):
        refs = self.refs.get(key, [])
        defs = {origin(r["source"]) for r in refs if r["role"] == "definition"}
        if not defs:
            raise ValueError("no indexed definition")
        sites = {origin(r["source"]) for r in refs}
        conflicts = [dict(file=f, start=a, end=b) for f, a, b in sorted(sites - {None})
                     if self.owners[f, a, b] != {key}]
        # Retain every AST occurrence, but expose each editable span only once.
        groups = defaultdict(lambda: defaultdict(int))
        sources = {}
        for ref in refs:
            loc = origin(ref["source"])
            if loc:
                sources[loc] = ref["source"]
                groups[loc][ref["module"], tuple(ref["defines"]), ref["role"]] += 1
        by_source = [
            dict(source=sources[loc], uses=[
                dict(module=module, defines=flags, role=role, count=count)
                for (module, flags, role), count in sorted(groups[loc].items())])
            for loc in sorted(groups)]
        return dict(symbol=key, exports=self.exports.get(key[1], []) if key in self.public else [], references=refs, definitions=len(defs), incomplete=True,
                    physicalOrigins=len(by_source), sharedOrigins=conflicts, bySource=by_source)

    def preview(self, module, name, new):
        result = self.find(module, name)
        if not re.fullmatch("[A-Za-z_][A-Za-z_0-9]{0,62}", new) or new.upper() in self.names or new.upper() in self.exports:
            raise ValueError("invalid or occupied replacement")
        if result["sharedOrigins"] or result["definitions"] != 1 or name.upper() in self.missing:
            raise ValueError("ambiguous or incomplete physical origins")
        edits = defaultdict(set)
        for r in result["references"]:
            file, start, end = origin(r["source"])
            edits[file].add((start, end))
        changed = {}
        for file, sites in edits.items():
            path = (self.root / file).resolve()
            path.relative_to(self.root)
            raw = path.read_bytes()
            if raw != self.data[file]:
                raise ValueError("stale source")
            for start, end in sorted(sites, reverse=True):
                if raw[start:end].upper() != name.upper().encode():
                    raise ValueError("unexpected origin")
                raw = raw[:start] + new.encode() + raw[end:]
            changed[file] = raw
        self.verify(changed, result, name.upper().encode(), new.upper().encode())
        return changed

    def verify(self, changes, result, old, new):
        touched = {(r["defines"], r["module"]) for r in result["references"]}
        with tempfile.TemporaryDirectory(dir=self.work) as tmp:
            root = Path(tmp)
            for file in self.sources:
                if file.is_relative_to(self.root):
                    rel = file.relative_to(self.root)
                    (root / rel).parent.mkdir(parents=True, exist_ok=True)
                    (root / rel).write_bytes(changes.get(str(rel), file.read_bytes()))
            includes = [root / p.relative_to(self.root) if p.is_relative_to(self.root) else p
                        for p in self.includes]
            for (flags, module), baseline in self.hrb.items():
                out = self.work / "candidate.hrb"
                opts = relocate(self.options, self.root, root) or ("-n", "-m", "-w0")
                args = [ROOT / "bin/linux/gcc/harbour", module, *opts, "-q0",
                        "-gh", "-o" + str(out), *("-i" + str(p) for p in includes),
                        "-i" + str(ROOT / "include"), *("-d" + f for f in flags)]
                out.unlink(missing_ok=True)
                run = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
                if run.returncode:
                    raise ValueError("candidate compilation failed: " + module)
                expected = normalized(baseline, old if (flags, module) in touched else None, new)
                if normalized(out.read_bytes(), None, None) != expected:
                    raise ValueError("candidate changes HRB beyond routine names: " + module +
                                     " (" + (",".join(flags) or "default") + ")")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("-I", action="append", type=Path, default=[])
    parser.add_argument("--find", nargs=2, required=True, metavar=("DEFINING_MODULE", "NAME"))
    parser.add_argument("--owner", help="query a local in this routine")
    parser.add_argument("--preview", metavar="NEW_NAME")
    parser.add_argument("--profile", action="append", help="comma-separated defines, '-' for default")
    args = parser.parse_args()
    profiles = [tuple(x.split(",")) if x != "-" else () for x in args.profile or ["-"]]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        build(work)
        index = Project(work, args.project.resolve(), args.modules, profiles, [p.resolve() for p in args.I])
        try:
            report = index.find(*args.find, args.owner)
            if args.preview:
                if args.owner:
                    parser.error("preview supports routines only")
                changes = index.preview(*args.find, args.preview)
                report["regenerateHBX"] = sorted({r["file"] for r in report["exports"]})
                report["patch"] = "".join("".join(difflib.unified_diff(
                    index.data[file].decode().splitlines(True), data.decode().splitlines(True),
                    "a/" + file, "b/" + file)) for file, data in changes.items())
            print(json.dumps(report, indent=2))
        except ValueError as error:
            parser.error(str(error))
