"""Partial message index for ordinary hbclass.ch expansions. No source edits."""
import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import tempfile

from project_symbols import ROOT, build, origin, resolve
from syntax_tree import nodes


def variable(n):
    return n["name"].get("value") if n and n.get("kind") == "Variable" else None


def name_of_call(n):
    if n and n.get("kind") == "Call" and n["callee"]["kind"] == "Identifier":
        return n["callee"]["value"]


def method(n):
    if n.get("kind") == "MethodCall" and n["callee"]["kind"] == "Message":
        return n["callee"]["selector"].get("value")


def declared(types):
    for n in nodes(types):
        if n.get("kind") == "StrongType" and n["children"][0]["kind"] == "AS_CLASS":
            return n["children"][1]["value"]


def method_literals(trace, project, locate, links):
    """Only generated METHOD -> DECLARED rules from the indexed hbclass.ch."""
    header = (ROOT / "include/hbclass.ch").resolve()
    for row in trace.splitlines():
        if not row.startswith(b"match-literal\t"):
            continue
        _, pattern, result, literal, use = row.split(b"\t")
        first = locate(pattern, b"METHOD")
        if not first or first[0] != header:
            continue
        replacement = locate(result, b"DECLARED")
        if not replacement or replacement[0] != header:
            continue
        decl, impl = locate(literal, None), locate(use, None)
        if decl and impl:
            def relative(span):
                path, start, end = span
                return os.path.relpath(path, project), start, end
            links[relative(decl)].add(relative(impl))


class Messages:
    def __init__(self, work, project, modules, includes=(), flags=(), cache=None, summaries=None):
        if cache is not None:
            cache.begin(work, project, includes)
        self.parents = {}
        self.literal_links = {}
        self.members = {}
        self.signatures = []
        self.bodies = {}
        self.inline_blocks = {}
        self.sends = []
        self.issues = []
        self.routines = []
        self.declarations = defaultdict(list)
        summaries = summaries or {}
        self.registrations = {}
        for module in modules:
            if module in summaries:
                info = summaries[module]["classes"]
                for cls, bases in info["parents"].items():
                    if cls in self.parents:
                        raise ValueError("multiple definitions for " + cls)
                    self.parents[cls] = bases
                for item in info["members"]:
                    self.members[item["owner"], item["selector"]] = item
                self.signatures.extend(info["signatures"])
                self.issues.extend(info["issues"])
                continue
            pos = len(self.parents), len(self.signatures), len(self.issues)
            def parse():
                tree, links, inputs = {}, defaultdict(set), {(project / module).resolve()}
                resolve(work, project, module, flags, ROOT / "include", ROOT / "bin/linux/gcc/harbour",
                        extra=includes, tree=tree, included=inputs,
                        pp_flow=lambda trace, locate: method_literals(trace, project, locate, links),
                        options=("-n", "-m", "-w0"))
                return tree, links, inputs

            key = "messages", tuple(flags), module
            tree, links, _ = cache.load(key, parse, 2) if cache is not None else parse()
            self.literal_links[module] = links
            for fn in tree["children"]:
                if fn.get("kind") == "Declaration":
                    self.declarations[module].append(fn)
                    parts = fn.get("children", [])
                    if (len(parts) >= 3 and parts[0]["kind"] == "DECLARE" and
                            parts[1]["kind"] == "Identifier" and parts[2]["kind"] == "ClassInfo"):
                        for entry in nodes(parts[2]):
                            if entry.get("kind") == "DecMethod" and entry.get("children"):
                                token = entry["children"][0]
                                if token["kind"] == "Identifier":
                                    self.signatures.append(dict(owner=parts[1]["value"],
                                                                selector=token["value"],
                                                                source=token.get("source")))
                if fn.get("kind") == "Routine":
                    self.routines.append((module, fn))
                    self.register(module, fn)
            self.registrations[module] = dict(
                parents=dict(list(self.parents.items())[pos[0]:]),
                signatures=self.signatures[pos[1]:], issues=self.issues[pos[2]:],
                members=[m for m in self.members.values() if m["module"] == module])
        for cls, parents in self.parents.items():
            self.ancestors(cls)
            for parent in parents:
                if parent not in self.parents:
                    self.issues.append(dict(code="missing-base", owner=cls, base=parent))
        grouped = defaultdict(list)
        for module, fn in self.routines:
            grouped[module].append(fn)
        for module in modules:
            if module in summaries:
                self.sends.extend(summaries[module]["sends"])
            else:
                for fn in grouped[module]:
                    self.scan(module, fn)

    def register(self, module, fn):
        calls = [n for n in nodes(fn["body"]) if method(n)]
        new = [c for c in calls if method(c) == "NEW" and
               name_of_call(c["callee"]["receiver"]) == "HBCLASS"]
        if len(new) != 1 or len(new[0]["arguments"]) < 2:
            return
        label, bases = new[0]["arguments"][:2]
        if label["kind"] != "String" or not label.get("value"):
            return
        owner = label["value"].upper()
        if owner in self.parents:
            raise ValueError("multiple definitions for " + owner)
        if bases["kind"] == "IfInline":
            _, test, first, second = bases["children"]
            if test["kind"] not in ("True", "False"):
                raise ValueError("dynamic parent list")
            bases = first if test["kind"] == "True" else second
        parents = []
        for ref in bases.get("children", []):
            parent = name_of_call(ref["children"][-1]) if ref["kind"] == "FunRef" else None
            if not parent:
                self.issues.append(dict(code="unknown-base", owner=owner))
            elif parent != "HBOBJECT":
                parents.append(parent)
        self.parents[owner] = parents
        self.bodies[module, fn["name"]["value"]] = owner
        for call in calls:
            op, args = method(call), call["arguments"]
            if variable(call["callee"]["receiver"]) != "OCLASS":
                continue
            if op in ("ADDINLINE", "ADDMETHOD") and len(args) >= 2:
                labels = [args[0]]
            elif op == "ADDMULTIDATA" and len(args) >= 4:
                labels = args[3].get("children", [])
            else:
                continue
            for label in labels:
                if label["kind"] != "String" or not label.get("value"):
                    self.issues.append(dict(code="dynamic-member", owner=owner))
                    continue
                selector = label["value"].upper()
                src = label.get("stringifiedFrom") or label.get("source")
                if op == "ADDINLINE" and args[1]["kind"] == "CodeBlock":
                    self.inline_blocks[id(args[1])] = owner
                body = None
                if op == "ADDMETHOD" and args[1]["kind"] == "FunRef":
                    body = name_of_call(args[1]["children"][-1])
                    self.bodies[module, body] = owner
                for msg in ([selector, "_" + selector] if op == "ADDMULTIDATA" else [selector]):
                    if (owner, msg) in self.members:
                        self.issues.append(dict(code="duplicate-member", owner=owner, selector=msg))
                    self.members[owner, msg] = dict(owner=owner, selector=msg, registration=op, source=src,
                                                        module=module, implementation=body,
                                                        fragments=label.get("fragments", []))

    def ancestors(self, cls, seen=()):
        if cls in seen:
            raise ValueError("cyclic class graph")
        result = {cls}
        for parent in self.parents.get(cls, []):
            result.update(self.ancestors(parent, seen + (cls,)))
        return result

    def candidates(self, cls, selector, fixed):
        # Preserve ambiguity for sibling bases. This is not the VM method table.
        def lookup(receiver):
            if (receiver, selector) in self.members:
                return {receiver}
            return {target for base in self.parents.get(receiver, []) for target in lookup(base)}
        if not cls or cls not in self.parents:
            return []
        family = {cls} if fixed else {c for c in self.parents if cls in self.ancestors(c)}
        return sorted({target for c in family for target in lookup(c)})

    def scan(self, module, fn):
        name = fn["name"]["value"]
        env = {"SELF": self.bodies.get((module, name))}
        def parameters(groups):
            for group in groups:
                previous = None
                for item in group.get("children", []):
                    if previous and item["kind"] == "AsType":
                        env[previous] = declared(item)
                    previous = item.get("value") if item["kind"] == "Identifier" else None
                    if previous:
                        env[previous] = None  # even an untyped parameter shadows an outer name

        parameters(fn["parameters"])
        for stmt in fn["body"]:
            if stmt["kind"] == "VarDefs" and stmt["children"][0]["kind"] == "LOCAL":
                for decl in stmt["children"][1]["children"]:
                    env[decl["name"]["value"]] = declared(decl["types"])

        def receiver(n):
            if n and n.get("kind") == "Message":
                base = env.get(variable(n["receiver"]))
                cast = n["selector"].get("value")
                parents = self.parents.get(base, [])
                if cast == "SUPER" and parents:
                    return parents[0], "super"
                if cast in parents:
                    return cast, "qualified"
                return None, "unknown"
            key = variable(n)
            return env.get(key), "self" if key == "SELF" else ("declared" if env.get(key) else "unknown")

        def visit(n, context=None, access="read"):
            if isinstance(n, list):
                for item in n:
                    visit(item, context)
                return
            if not isinstance(n, dict):
                return
            kind = n.get("kind")
            if kind == "CodeBlock":
                outer = env.copy()
                parameters(n["parameters"])
                # hbclass.ch explicitly supplies Self as the first argument
                # of the registered inline method, unlike an ordinary block.
                owner = self.inline_blocks.get(id(n))
                if owner and n["parameters"]:
                    params = n["parameters"][0].get("children", [])
                    if params and params[0].get("value") == "SELF":
                        env["SELF"] = owner
                visit(n["body"], context)
                env.clear()
                env.update(outer)
            elif kind == "WithObject":
                items = n["children"]
                visit(items[1], context)
                visit(items[2:], items[1])
            elif kind == "Assignment":
                visit(n["left"], context, "write")
                visit(n["right"], context)
            elif kind == "MethodCall":
                visit(n["callee"], context, "call")
                visit(n["arguments"], context)
            elif kind == "Message":
                token = n["selector"]
                src = token.get("source")
                base = n["receiver"] or context
                cls, via = receiver(base)
                literal = token.get("value") if token["kind"] == "Identifier" else None
                selector = ("_" if access == "write" else "") + literal if literal else None
                targets = self.candidates(cls, selector, via in ("super", "qualified"))
                self.sends.append(dict(module=module, routine=name, selector=selector,
                                       receiver=variable(base), declared=cls, access=access,
                                       via=via if n["receiver"] else "with", source=src,
                                       candidates=targets))
                visit(n["receiver"], context)
            else:
                for child in n.values():
                    visit(child, context)
        visit(fn["body"])

    def find(self, selector):
        keys = {selector.upper(), "_" + selector.upper()}
        members = [m for (owner, msg), m in self.members.items() if msg in keys]
        sends = [s for s in self.sends if s["selector"] in keys]
        shared = defaultdict(set)
        for send in sends:
            if send["source"]:
                shared[origin(send["source"])].update(send["candidates"])
        return dict(incomplete=True, parents=self.parents, declarations=members, sends=sends,
                    signatures=[s for s in self.signatures if s["selector"] in keys],
                    dynamic=[s for s in self.sends if not s["selector"]], diagnostics=self.issues,
                    ambiguousOrigins=[dict(file=f, start=a, end=b, owners=sorted(owners))
                                      for (f, a, b), owners in shared.items() if len(owners) > 1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("--find", required=True)
    parser.add_argument("-I", type=Path, action="append", default=[])
    parser.add_argument("-D", action="append", default=[])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        build(work)
        index = Messages(work, args.project.resolve(), args.modules, [p.resolve() for p in args.I], args.D)
        print(json.dumps(index.find(args.find), indent=2))
