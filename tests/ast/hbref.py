"""Integrated preview for one explicit Harbour profile. Never apply edits to user files."""
import argparse
from collections import defaultdict
import difflib
import hashlib
import json
from pathlib import Path
import re
import tempfile

from messages import Messages
from nominal_contracts import build, inspect
from project_symbols import Project, origin
from reopen import Units, compile_unit
from selector_plan import plan


class Index:
    def __init__(self, work, root, modules, includes):
        units = Units()
        for module in modules:
            if module.startswith("-") or Path(module).is_absolute() or Path(module).suffix.lower() != ".prg":
                raise ValueError("expected project-relative PRG")
            (root / module).resolve(strict=True).relative_to(root)
            units.restore(module, *compile_unit(work, root, module, includes))
        self.project = Project(work, root, modules, [()], includes, cache=units)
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
        elif kind == "method":
            result = plan(self.messages, self.project.root, [owner], old, new)
            if result["conflicts"]:
                raise ValueError(("method conflicts", result["conflicts"]))
            review.extend(result["review"])
            sites = {origin(r) for r in result["proposals"]}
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


def preview(work, root, modules, operations, includes=()):
    if not operations:
        raise ValueError("at least one rename required")
    before = Index(work, root, modules, includes)
    edits = defaultdict(list)
    review, destinations = [], set()
    for i, (kind, owner, old, new) in enumerate(operations):
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,62}", new) or old.upper() == new.upper():
            raise ValueError("invalid replacement")
        namespace = (kind, owner.upper() if kind == "method" else "", new.upper())
        if namespace in destinations:
            raise ValueError("duplicate destination")
        destinations.add(namespace)
        sites, notes = before.sites(kind, owner, old, new)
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
        after = Index(work, candidate, modules, paths)
        for i, (kind, owner, old, new) in enumerate(operations):
            actual, _ = after.sites(kind, owner, new, old, reverse=True)
            if actual != expected[i]:
                raise ValueError(("changed binding or unexpected capture", kind, new))
        if after.contracts["issues"] or before.contracts["issues"]:
            review.append(dict(reason="contract-diagnostics", before=before.contracts["issues"],
                               after=after.contracts["issues"]))
    report = dict(previewOnly=True, incomplete=True, operations=operations, review=review,
                  sha256=digests, sites=sum(map(len, expected)),
                  patch=b"".join(patch).decode("utf-8", errors="backslashreplace"))
    return report, changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("-I", type=Path, action="append", default=[])
    parser.add_argument("--probe", type=Path, help="trusted bindings built with --nominal")
    kinds = ("function", "method", "type")
    for kind in kinds:
        parser.add_argument("--" + kind, nargs=3, action="append", default=[], metavar=("OWNER", "OLD", "NEW"))
    args = parser.parse_args()
    ops = [(kind, *op) for kind in kinds for op in getattr(args, kind)]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        if args.probe:
            (work / "bindings").symlink_to(args.probe.resolve(strict=True))
        else:
            build(work)
        try:
            result, _ = preview(work, args.project.resolve(), args.modules, ops, [p.resolve() for p in args.I])
            print(json.dumps(result, indent=2))
        except (ValueError, OSError, RuntimeError) as exc:
            parser.error(str(exc)[:1000])
