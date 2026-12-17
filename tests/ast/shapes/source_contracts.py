"""Experimental source contracts. Read the active PP expansions and the real parser AST."""
import argparse
import difflib
from collections import Counter
import json
from pathlib import Path
import re
import tempfile

from analyze import LITERALS, ROOT, analyze, compile_probe, resolve
from syntax_tree import nodes


def collect(project, module, tree, trace, locate):
    def token(key):
        span = locate(key, None)
        if not span:
            raise ValueError("missing physical origin in " + module)
        file, start, end = span
        value = file.read_bytes()[start:end].decode()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", value):
            raise ValueError("expected a simple name in " + module)
        return value, dict(file=str(file.relative_to(project)), start=start, end=end)

    fields, marks = [], set()
    constants = tree["constantOrigins"] = set()
    for row in trace.splitlines():
        if row.startswith(b"shape-field\t"):
            _, owner, field, kind, annotation, array = row.split(b"\t")
            if array == b"1":
                typ = "ARRAY OF HASH OF " + token(kind)[0].upper()
            elif annotation.decode() in marks:
                typ = "HASH OF " + token(annotation)[0].upper()
            else:
                typ = token(kind)[0].upper()
            name, origin = token(field)
            fields.append(dict(shape=token(owner)[0].upper(), field=name,
                               type=typ, source=origin, access="declare"))
        elif row.startswith(b"shape-type\t"):
            marks.add(row.split(b"\t")[1].decode())
        elif row.startswith(b"shape-constant\t"):
            loc = locate(row.split(b"\t")[1], None)
            if loc:
                file, start, end = loc
                constants.add((str(file.relative_to(project)), start, end))
        elif row == b"shape-invalid":
            raise ValueError("expected literal key in DECLARE HASH in " + module)

    def nominal(node):
        while node["kind"] in ("AsType", "StrongType") and len(node["children"]) == 1:
            node = node["children"][0]
        key = node.get("typeOrigin")
        if key not in marks:
            return None
        used[key] += 1
        return token(key.encode())[0].upper()

    # Count actual parser uses, not the number of intermediate rewrites.
    used = Counter()
    signatures = {}
    for unit in tree["children"]:
        if unit["kind"] == "Declaration":
            parts = unit["children"]
            result = nominal(parts[-1])
            if result:
                if len(parts) != 3 or parts[0]["kind"] != "DECLARE":
                    raise ValueError("only zero-argument factory declarations supported")
                name = parts[1]["value"]
                if name in signatures:
                    raise ValueError("duplicate declaration " + name)
                signatures[name] = {"$return": result}
        elif unit["kind"] == "Routine":
            name = unit["name"]["value"]
            for group in unit["parameters"]:
                previous = None
                for item in group["children"]:
                    if item["kind"] == "AsType":
                        shape = nominal(item)
                        if shape and previous:
                            signatures.setdefault(name, {})[previous] = shape
                    previous = item.get("value") if item["kind"] == "Identifier" else None
    # Intermediate translations may be discarded by later PP rules.
    # Only annotations still present in the parser tree can be unsupported.
    active = Counter(n["typeOrigin"] for n in nodes(tree) if "typeOrigin" in n)
    if any(active[key] > used[key] for key in marks):
        raise ValueError("unsupported active AS HASH OF in " + module)
    tree["contracts"] = (fields, signatures)


def inspect(project, modules, work, start_routine=None, defines=()):
    trees, shapes, signatures, declarations = {}, {}, {}, {}
    problems = []
    for module in modules:
        tree = trees[module] = {}
        resolve(work, project, module, defines, ROOT / "include", ROOT / "bin/linux/gcc/harbour",
                tree=tree, contracts=lambda *args: collect(project, module, *args))
        fields, routines = tree["contracts"]
        local = {}
        for entry in fields:
            owner, field, kind = entry["shape"], entry["field"], entry["type"]
            if field in local.setdefault(owner, {}):
                raise ValueError("unsupported or repeated declaration " + owner + " " + field)
            local[owner][field] = kind
            old = declarations.setdefault((owner, field), entry)
            if old != entry:
                raise ValueError("conflicting field origins for " + owner + " " + field)
        for entry in fields:
            typ = entry["type"]
            if typ.startswith(("HASH OF ", "ARRAY OF HASH OF ")):
                if typ.split()[-1] not in local:
                    problems.append(dict(code="unresolved-field-type", source=entry["source"]))
            elif typ not in LITERALS.values():
                raise ValueError("unsupported type " + typ)
        for owner, schema in local.items():
            if shapes.setdefault(owner, schema) != schema:
                raise ValueError("different active definitions for " + owner)
        names = {u["name"]["value"] for u in tree["children"] if u["kind"] == "Routine"}
        for name, params in routines.items():
            if name not in names or not set(params.values()) <= local.keys():
                problems.append(dict(code="unresolved-contract", module=module, routine=name))
        signatures[module] = routines
    if not declarations or not any(signatures.values()):
        problems.append(dict(code="no-contracts"))
    if problems:
        return dict(fields=[], diagnostics=problems)
    spec = dict(shapes=shapes, modules=signatures)
    if start_routine:
        from flow import trace
        spec["entry"] = start_routine
        report = trace(project, spec, work, prepared=trees)
    else:
        report = analyze(project, spec, work, prepared=trees)
    # A PP literal can also be used as ordinary text or in an untyped routine.
    # Account for every expansion of each candidate location in the selected ASTs.
    def location(src):
        return src["file"], src["start"], src["end"]

    all_strings = Counter(location(n["source"]) for tree in trees.values()
                          for n in nodes(tree["children"]) if n.get("kind") == "String" and "source" in n)
    indexed = Counter(location(r["source"]) for r in report["fields"])
    for file, start, end in indexed:
        loc = (file, start, end)
        if all_strings[loc] != indexed[loc]:
            report["diagnostics"].append(dict(code="mixed-literal-origin",
                                               source=dict(file=file, start=start, end=end)))
    report["fields"].extend(declarations.values())
    constants = set().union(*(t["constantOrigins"] for t in trees.values()))
    # Prefer a more specific mixed-use diagnostic, once per physical origin.
    constants.difference_update(location(d["source"]) for d in report["diagnostics"] if d.get("source"))
    for ref in report["fields"]:
        if location(ref["source"]) in constants:
            constants.remove(location(ref["source"]))
            report["diagnostics"].append(dict(code="indirect-key", source=ref["source"]))
    if not start_routine:
        report["scope"] = "explicitly contracted routines in the selected modules"
    return report


def references(project, report, shape, field):
    """Keep separate expansions, including those sharing one editable literal."""
    files = {}

    def position(src):
        path = src["file"]
        if path not in files:
            files[path] = (project / path).read_bytes()
        before = files[path][:src["start"]]
        return dict(src, line=1 + before.count(b"\n"), byteColumn=len(before) - before.rfind(b"\n"))

    found = []
    for ref in report["fields"]:
        if ref["shape"] == shape.upper() and ref["field"] == field:
            item = dict(ref, source=position(ref["source"]))
            if ref.get("receiver"):
                item["receiver"] = position(ref["receiver"])
            found.append(item)
    origins = {(r["source"]["file"], r["source"]["start"], r["source"]["end"]) for r in found}
    return dict(scope=report.get("scope", "selected modules"), diagnostics=report["diagnostics"],
                fields=found, physicalOrigins=len(origins))


def preview(project, report, shape, old, new):
    """Compute a candidate patch for the indexed scope only. Never edit input files."""
    if report["diagnostics"] or not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", new):
        raise ValueError("diagnostics present or invalid replacement")
    items = [r for r in report["fields"] if r["shape"] == shape.upper()]
    if any(r["field"] == new for r in items):
        raise ValueError("target field already exists")
    refs = [r for r in items if r["field"] == old]
    if not any(r["access"] == "declare" for r in refs) or len(refs) < 2:
        raise ValueError("field declaration or use missing")
    grouped = {}
    for ref in refs:
        src = ref["source"]
        grouped.setdefault(src["file"], set()).add((src["start"], src["end"]))
    changes = {}
    for file, locations in grouped.items():
        path = (project / file).resolve()
        path.relative_to(project)
        text = path.read_bytes()
        prior = len(text)
        for start, end in sorted(locations, reverse=True):
            if end > prior or text[start:end] != old.encode():
                raise ValueError("overlapping or stale source")
            text = text[:start] + new.encode() + text[end:]
            prior = start
        changes[file] = text
    return changes


def patch(project, changes):
    for file, data in sorted(changes.items()):
        before = (project / file).read_bytes().splitlines(True)
        yield from difflib.diff_bytes(difflib.unified_diff, before, data.splitlines(True),
                                      ("a/" + file).encode(), ("b/" + file).encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("--level", type=int, choices=(0, 1, 2), default=0)
    parser.add_argument("-D", "--define", action="append", default=[], help="active PP definition, repeatable")
    parser.add_argument("--references", nargs=2, metavar=("SHAPE", "FIELD"))
    parser.add_argument("--entry", help="follow direct calls from this zero-argument function")
    parser.add_argument("--preview", nargs=3, metavar=("SHAPE", "OLD", "NEW"))
    args = parser.parse_args()
    if args.references and (args.preview or not args.level):
        parser.error("references require level 1 or 2 and cannot be combined with preview")
    if args.preview and args.level != 2:
        parser.error("preview requires --level 2")
    if args.level == 0:
        print("Source contract analysis disabled")
        raise SystemExit(0)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        compile_probe(work)
        try:
            project = args.project.resolve()
            report = inspect(project, args.modules, work, args.entry, args.define)
            if args.references:
                report = references(project, report, *args.references)
            if args.preview and not report["diagnostics"]:
                changes = preview(project, report, *args.preview)
                report["candidatePatch"] = b"".join(patch(project, changes)).decode()
        except ValueError as exc:
            report = dict(fields=[], diagnostics=[dict(code="invalid-contract", detail=str(exc))])
        report["severity"] = "warning" if args.level == 1 else "error"
        print(json.dumps(report, indent=2))
        raise SystemExit(int(args.level == 2 and bool(report["diagnostics"])))
