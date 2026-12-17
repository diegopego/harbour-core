"""Read-only declaration checks. No type inference from expressions or control flow."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import tempfile

from argument_contracts import parameters, policy, unstable_blocks
from messages import Messages, build, name_of_call, nodes, variable
from routines import Routines

LITERALS = {"Integer": "NUMERIC", "Double": "NUMERIC", "String": "CHARACTER",
            "True": "LOGICAL", "False": "LOGICAL", "NUM_DATE": "DATE",
            "TIMESTAMP": "TIMESTAMP", "CodeBlock": "BLOCK", "Array": "ARRAY", "Hash": "HASH"}


def primitive(annotation):
    for item in nodes(annotation):
        kind = item.get("kind")
        if kind in ("AS_NUMERIC", "AS_CHARACTER", "AS_LOGICAL"):
            return kind[3:]
        if kind == "AS_DATE" and item.get("spelling"):
            return "DATE" if item["spelling"] == "DATE" else "TIMESTAMP"


def inspect(index):
    trees = defaultdict(lambda: {"children": []})
    returns = defaultdict(list)
    for module, routine in index.routines:
        trees[module]["children"].append(routine)
    routines = Routines(trees)
    for module, declarations in index.declarations.items():
        for declaration in declarations:
            parts = declaration.get("children", [])
            if (len(parts) >= 3 and parts[0]["kind"] == "DECLARE"
                    and parts[1]["kind"] == "Identifier" and parts[-1]["kind"] == "AsType"):
                returns[module, parts[1]["value"]].append(primitive(parts[-1]))

    def result_type(module, name):
        types = returns.get((module, name), [])
        return types[0] if len(types) == 1 else None

    events = []

    def compare(kind, expected, expr, src, **detail):
        if not expected:
            return
        actual = None
        basis = "unknown"
        if expr:
            if variable(expr):
                actual = env.get(variable(expr))
                basis = "declaration"
            elif expr["kind"] in LITERALS:
                actual = LITERALS[expr["kind"]]
                basis = "literal"
            elif name_of_call(expr):
                matches = routines.lookup(module, name_of_call(expr))
                if len(matches) == 1:
                    actual = result_type(matches[0][0], name_of_call(expr))
                    basis = "declared-return"
        status = "review" if not actual else "same" if actual == expected else "mismatch"
        events.append(dict(module=module, routine=fn["name"]["value"], kind=kind, status=status,
                           expected=expected, actual=actual, basis=basis, source=src, **detail))

    def call(n):
        name = name_of_call(n)
        args = n["arguments"]
        targets = routines.lookup(module, name)
        if name == "EVAL" and args and not targets:
            block, *args = args
            target = block if block["kind"] == "CodeBlock" else blocks.get(variable(block))
            if not target:
                events.append(dict(module=module, kind="eval", status="review",
                                   reason="unknown-block", source=n["callee"].get("source")))
                return
        elif len(targets) == 1:
            target = targets[0][1]
        else:
            return
        for pos, (token, expected) in enumerate(parameters(target, primitive), 1):
            arg = args[pos - 1] if pos <= len(args) else None
            compare("argument", expected, arg, n["callee"].get("source"), call=name,
                    position=pos, parameter=token["value"], parameterSource=token.get("source"),
                    argumentSource=arg["name"].get("source") if variable(arg) else None)

    def visit(n, result):
        if isinstance(n, list):
            for child in n:
                visit(child, result)
        if not isinstance(n, dict):
            return
        kind = n.get("kind")
        if kind == "CodeBlock":
            saved, active = env.copy(), blocks.copy()
            for token, annotation in parameters(n, primitive):
                env[token["value"]] = annotation
                blocks.pop(token["value"], None)
            visit(n["body"], None)
            env.clear()
            env.update(saved)
            blocks.clear()
            blocks.update(active)
            return
        if kind == "Assignment" and variable(n["left"]):
            name = variable(n["left"])
            compare("assignment", env.get(name), n["right"] if n["operator"] == ":=" else None,
                    n["left"]["name"].get("source"), variable=name, operator=n["operator"])
        elif kind == "Return":
            compare("return", result, n["children"][0] if n["children"] else None, n.get("source"))
        elif name_of_call(n):
            call(n)
        for child in n.values():
            visit(child, result)

    for module, fn in index.routines:
        env = {token["value"]: annotation for token, annotation in parameters(fn, primitive)}
        blocks = {}
        unstable = unstable_blocks(fn)
        for stmt in fn["body"]:
            if stmt["kind"] == "VarDefs" and stmt["children"][0]["kind"] == "LOCAL":
                for decl in stmt["children"][1]["children"]:
                    name = decl["name"]["value"]
                    env[name] = primitive(decl["types"])
                    init = decl.get("initializer")
                    if init:
                        compare("initializer", env[name], init, decl["name"].get("source"), variable=name)
                        if init["kind"] == "CodeBlock" and name not in unstable:
                            blocks[name] = init
        visit(fn["body"], result_type(module, fn["name"]["value"]))
    return events


def report(index, project, level):
    data, code = policy(inspect(index) if level != "off" else [], level)
    files = {}
    for event in data["events"]:
        src = event.get("argumentSource") or event.get("source")
        if src:
            file = src["file"]
            if file not in files:
                files[file] = (project / file).read_bytes()
            event.update(file=file, line=files[file].count(b"\n", 0, src["start"]) + 1)
    return data, code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("--level", choices=["off", "warn", "error"], default="off")
    parser.add_argument("-I", type=Path, action="append", default=[])
    parser.add_argument("-D", action="append", default=[])
    args = parser.parse_args()
    index = None
    if args.level != "off":
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).resolve()
            build(work)
            index = Messages(work, args.project.resolve(), args.modules,
                             [p.resolve() for p in args.I], args.D)
    data, code = report(index, args.project.resolve(), args.level)
    print(json.dumps(data, indent=2))
    raise SystemExit(code)
