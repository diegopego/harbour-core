"""Optional project check for explicitly declared AS CLASS argument types."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import tempfile

from messages import Messages, build, declared, name_of_call, nodes, variable
from routines import Routines


def parameters(target, annotation_type=declared):
    result = []
    for group in target["parameters"]:
        items = group.get("children", [])
        for i, token in enumerate(items):
            if token["kind"] == "Identifier":
                annotation = items[i + 1] if i + 1 < len(items) else None
                cls = annotation_type(annotation) if annotation and annotation["kind"] == "AsType" else None
                result.append((token, cls))
    return result


def unstable_blocks(fn):
    # Accept only a literal initializer whose visible uses are direct Eval
    # targets. Discard the entire routine's binding on writes or escapes.
    targets = {id(n["arguments"][0]) for n in nodes(fn["body"])
               if name_of_call(n) == "EVAL" and n["arguments"]}
    unstable = set()
    for n in nodes(fn["body"]):
        if variable(n) and id(n) not in targets:
            unstable.add(variable(n))
        if n.get("kind") == "ByReference":
            unstable.add(n["target"].get("value"))
    return unstable


def inspect(index):
    trees = defaultdict(lambda: {"children": []})
    for module, fn in index.routines:
        trees[module]["children"].append(fn)
    routines = Routines(trees)
    events = []

    def check(call, module, env, blocks):
        name = name_of_call(call)
        args = call["arguments"]
        site = dict(module=module, call=name, source=call["callee"].get("source"))
        matches = routines.lookup(module, name)
        if name == "EVAL" and args and not matches:
            block, *args = args
            key = variable(block)
            site["block"] = key
            target = block if block["kind"] == "CodeBlock" else blocks.get(key)
            if not target:
                events.append(dict(site, status="review", reason="unknown-block"))
                return
        elif len(matches) == 1:
            site["definitionModule"], target = matches[0]
        elif matches:
            events.append(dict(site, status="review", reason="ambiguous-routine"))
            return
        else:
            return
        for pos, (param, expected) in enumerate(parameters(target), 1):
            if not expected:
                continue
            arg = args[pos - 1] if pos <= len(args) else None
            actual = env.get(variable(arg))
            entry = dict(site, position=pos, parameter=param["value"], expected=expected,
                         parameterSource=param.get("source"), argument=variable(arg), actual=actual,
                         argumentSource=arg["name"].get("source") if variable(arg) else None)
            if actual == expected:
                status = "same"
            elif not actual or actual not in index.parents or expected not in index.parents or index.issues:
                status = "review"
            elif expected in index.ancestors(actual):
                status = "subclass"
            elif any({actual, expected} <= index.ancestors(c) for c in index.parents):
                status = "review"
            else:
                # This is a declaration policy. The runtime object may differ.
                status = "mismatch"
            events.append(dict(entry, status=status))

    def visit(n, module, env, blocks):
        if isinstance(n, list):
            for item in n:
                visit(item, module, env, blocks)
        if not isinstance(n, dict):
            return
        if n.get("kind") == "CodeBlock":
            env, blocks = env.copy(), blocks.copy()
            for token, cls in parameters(n):
                env[token["value"]] = cls
                blocks.pop(token["value"], None)
        if name_of_call(n):
            check(n, module, env, blocks)
        for child in n.values():
            visit(child, module, env, blocks)

    for module, fn in index.routines:
        env = {token["value"]: cls for token, cls in parameters(fn)}
        blocks = {}
        unstable = unstable_blocks(fn)
        for stmt in fn["body"]:
            if stmt["kind"] == "VarDefs" and stmt["children"][0]["kind"] == "LOCAL":
                for decl in stmt["children"][1]["children"]:
                    key = decl["name"]["value"]
                    env[key] = declared(decl["types"])
                    init = decl.get("initializer")
                    if init and init["kind"] == "CodeBlock" and key not in unstable:
                        blocks[key] = init
        visit(fn["body"], module, env, blocks)
    return events


def policy(events, level):
    if level not in ("off", "warn", "error"):
        raise ValueError(level)
    rows = [] if level == "off" else events
    count = sum(row["status"] == "mismatch" for row in rows)
    report = dict(level=level, incomplete=True, mismatches=count,
                  reviews=sum(row["status"] == "review" for row in rows), events=rows)
    return report, int(level == "error" and count > 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("--level", choices=["off", "warn", "error"], default="off")
    parser.add_argument("-I", type=Path, action="append", default=[])
    parser.add_argument("-D", action="append", default=[])
    args = parser.parse_args()
    events = []
    if args.level != "off":
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).resolve()
            build(work)
            index = Messages(work, args.project.resolve(), args.modules,
                             [p.resolve() for p in args.I], args.D)
            events = inspect(index)
    report, code = policy(events, args.level)
    for row in report["events"]:
        if row["status"] == "mismatch":
            src = row.get("argumentSource") or row.get("source")
            if src:
                path = args.project / src["file"]
                row["file"] = src["file"]
                row["line"] = path.read_bytes().count(b"\n", 0, src["start"]) + 1
    print(json.dumps(report, indent=2))
    raise SystemExit(code)
