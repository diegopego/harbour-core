"""Experimental, read-only nominal NUMERIC checker for explicit Harbour modules."""
import argparse
from collections import defaultdict
import json
import os
import operator
import re
from pathlib import Path
import subprocess
import tempfile

from argument_contracts import parameters
from messages import ROOT, name_of_call, nodes, origin, resolve, variable
from primitive_contracts import LITERALS, primitive
from routines import Routines


def build(work):
    subprocess.run(["sh", "tests/ast/build-probe.sh", work, "--nominal"], cwd=ROOT, check=True)


def bounds(tokens):
    # Only signed decimal integers, within a portable exact range.
    match = re.fullmatch(rb"RANGE (-? ?[0-9]{1,10}) TO (-? ?[0-9]{1,10})",
                         b" ".join(tokens).upper())
    if match:
        lo, hi = (int(item.replace(b" ", b"")) for item in match.groups())
        if -(2**31) <= lo <= hi < 2**31:
            return [lo, hi]
    return []


INTEGER_OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


def literal(n):
    if n["kind"] == "Integer":
        return int(n["value"])
    if n["kind"] == "Double":
        return float(n["value"])
    if n["kind"] == "Binary" and n["operator"] in INTEGER_OPS:
        # Restrict every intermediate to exact, portable integers.
        left, right = literal(n["left"]), literal(n["right"])
        if all(type(v) is int and -(2**31) <= v < 2**31 for v in (left, right)):
            result = INTEGER_OPS[n["operator"]](left, right)
            if -(2**31) <= result < 2**31:
                return result
        return None
    if n["kind"] == "Unary" and n["operator"] in ("+", "-"):
        value = literal(n["operand"])
        if value is not None:
            return -value if n["operator"] == "-" else value
    if n["kind"] in ("PareExpList", "ExpList") and len(n["children"]) == 1:
        return literal(n["children"][0])
    return None


def read(work, root, module, flags, included=None, extra=(), events=None, pp_flow=None, options=()):
    tree = {}
    types = {}

    def collect(tree, trace, locate):
        def source(key):
            span = locate(key, None)
            if not span:
                raise ValueError(f"{module}: missing nominal token origin")
            file, start, end = span
            return dict(file=os.path.relpath(file, root), start=start, end=end)

        for row in trace.splitlines():
            if row.startswith(b"nom-decl\t"):
                _, key, add = row.split(b"\t")
                src = source(key)
                file, start, end = origin(src)
                name = (root / file).read_bytes()[start:end].decode("ascii").upper()
                types[key.decode()] = dict(name=name, source=src, additive=add == b"1")
            elif row.startswith(b"nom-range\t"):
                _, key, *tokens = row.split(b"\t")
                decl = types[key.decode()]
                if (len(tokens) >= 7 and [t.upper() for t in tokens[-3:-1]] == [b"ERROR", b"ID"]
                        and re.fullmatch(rb"[A-Za-z_][A-Za-z_0-9]*", tokens[-1])):
                    decl["errorId"] = tokens[-1].decode("ascii")
                    tokens = tokens[:-3]
                decl["range"] = bounds(tokens)
        for token in list(nodes(tree)):
            if "nominal" in token:
                key = token.pop("declaration")
                if token["nominal"] != "base":
                    if key not in types:
                        raise ValueError(f"{module}: unrecognized nominal declaration")
                    token["type"] = types[key]
                token["source"] = source(token.pop("occurrence").encode())

    accesses = resolve(work, root, module, flags, ROOT / "include", ROOT / "bin/linux/gcc/harbour",
            extra=extra, pp_flow=pp_flow, tree=tree, included=included, contracts=collect, options=options or ("-n", "-m", "-w0"))
    if events is not None:
        events.extend(accesses)
    return tree, list(types.values())


def annotation(items):
    for item in nodes(items):
        if item.get("nominal") == "type":
            return origin(item["type"]["source"])
    return primitive(items)


def inspect(work, root, modules, flags=(), cache=None, summaries=None):
    summaries = summaries or {}
    if cache is not None:
        cache.begin(work, root, ())
    trees, types, issues, references = {}, {}, [], []
    signatures = defaultdict(list)
    for module in modules:
        def parse():
            inputs = {(root / module).resolve()}
            return (*read(work, root, module, flags, inputs), inputs)

        key = "nominal", tuple(flags), module
        tree, declarations, _ = cache.load(key, parse, 2) if cache is not None else parse()
        trees[module] = tree
        seen = set()
        for decl in declarations:
            key = origin(decl["source"])
            if decl["name"] in seen or (key in types and types[key] != decl):
                issues.append(dict(status="error", reason="duplicate-or-divergent-type",
                                   module=module, source=decl["source"]))
            seen.add(decl["name"])
            if decl.get("range") == []:
                issues.append(dict(status="error", reason="invalid-range",
                                   module=module, source=decl["source"]))
            types[key] = decl
        if module in summaries:
            references.extend(summaries[module]["references"])
        for n in (() if module in summaries else nodes(tree)):
            if n.get("nominal") in ("type", "new", "validate"):
                references.append(dict(module=module, role=n["nominal"], source=n["source"],
                                       declaration=n["type"]["source"]))
        for n in tree["children"]:
            parts = n.get("children", [])
            if (n["kind"] == "Declaration" and len(parts) >= 3 and
                    parts[0]["kind"] == "DECLARE" and parts[-1]["kind"] == "AsType"):
                formals = []
                for sub in nodes(parts[2:-1]):
                    if sub.get("kind") == "FormalList":
                        items = sub["children"]
                        if items and items[-1]["kind"] == "AsType":
                            formals.append(annotation(items[-1]))
                signatures[module, parts[1]["value"]].append((list(reversed(formals)), annotation(parts[-1])))
    routines = Routines(trees)

    def label(t):
        return types[t]["name"] if t in types else t

    def issue(reason, node, expected=None, actual=None, status="error"):
        src = next((v["source"] for v in nodes(node) if v.get("source")), fn["name"].get("source"))
        issues.append(dict(status=status, reason=reason, source=src, module=module,
                           routine=fn["name"]["value"], expected=label(expected), actual=label(actual),
                           expectedOrigin=types.get(expected, {}).get("source"),
                           actualOrigin=types.get(actual, {}).get("source")))

    def check(expected, actual, node, reason):
        if not actual and types.get(expected, {}).get("range"):
            issue("validation-required", node, expected)
            return
        if expected in types or actual in types:
            if not expected or not actual:
                issue(reason, node, expected, actual, "review")
            elif expected != actual:
                issue(reason, node, expected, actual)

    def signature(module, name):
        options = signatures[module, name]
        return options[0] if len(options) == 1 else ([], None)

    def infer(n):
        if not n:
            return None
        kind = n.get("kind")
        if kind in LITERALS:
            if kind == "CodeBlock":
                issue("block-not-checked", n, status="review")
            return LITERALS[kind]
        if kind == "Nominal":
            if len(n["children"]) != 1:
                issue("constructor-arity", n)
                return None
            value = n["children"][0]
            if n["nominal"] == "validate":
                key = origin(n["type"]["source"])
                args = value.get("arguments", [])
                if (name_of_call(value) != "PMRANGECHECK" or len(args) != 4
                        or [literal(a) for a in args[1:3]] != types[key].get("range")
                        or args[3].get("kind") != "String"
                        or args[3].get("value", "").upper() != types[key].get("errorId", types[key]["name"]).upper()):
                    issue("invalid-validator", n, key)
                elif infer(args[0]) in types:
                    issue("explicit-base-required", n, key)
                return key
            actual = infer(value)
            if n["nominal"] == "base":
                if actual not in types:
                    issue("expected-nominal", n, actual=actual, status="error" if actual else "review")
                return "NUMERIC"
            key = origin(n["type"]["source"])
            limits = types[key].get("range")
            if actual and actual != "NUMERIC":
                issue("constructor-input", n, "NUMERIC", actual)
            elif limits:
                number = literal(value)
                if number is None:
                    issue("validation-required", n, key, actual)
                elif not limits[0] <= number <= limits[1]:
                    issue("outside-range", n, key, actual)
                    issues[-1].update(value=number, limits=limits)
            elif not actual:
                issue("constructor-input", n, "NUMERIC", actual, "review")
            return key
        if kind == "Variable":
            return env.get(variable(n))
        if kind == "Unary":
            actual = infer(n["operand"])
            if actual in types:
                if types[actual]["additive"] and n["operator"] in ("+", "-"):
                    return actual
                issue("unary-" + n["operator"], n, actual=actual)
            elif actual == "NUMERIC" and n["operator"] in ("+", "-"):
                return actual
            return None
        if kind == "Binary":
            left, right = infer(n["left"]), infer(n["right"])
            op = n["operator"]
            if left in types or right in types:
                if not left or not right:
                    issue("unknown-operand", n, left, right, "review")
                elif left != right:
                    issue("mixed-operands", n, left, right)
                elif op in ("+", "-") and types[left]["additive"]:
                    return left
                elif op in ("=", "==", "!=", "<>"):
                    return "LOGICAL"
                else:
                    issue("operator-" + op, n, left, right)
                return None
            if left == right == "NUMERIC" and op in ("+", "-", "*", "/"):
                return "NUMERIC"
        elif kind == "Assignment":
            target = variable(n["left"])
            actual = infer(n["right"])
            if n["operator"] == ":=":
                check(env.get(target), actual, n["left"], "assignment")
            elif env.get(target) in types or actual in types:
                issue("compound-assignment", n, status="review")
            return actual
        elif kind == "Return":
            check(result, infer(n["children"][0]) if n["children"] else None, n, "return")
        elif kind == "ByReference":
            if env.get(n["target"].get("value")) in types:
                issue("by-reference", n, status="review")
        elif name_of_call(n):
            name = name_of_call(n)
            targets = routines.lookup(module, name)
            args = [infer(arg) for arg in n["arguments"]]
            if len(targets) == 1:
                owner, target = targets[0]
                formal = parameters(target, annotation)
                returns = signature(owner, name)[1]
                caller = signature(module, name)
                target_types = [t for _, t in formal]
                if (caller != ([], None) and caller != (target_types, returns)
                        and any(t in types for t in caller[0] + target_types + [caller[1], returns])):
                    issue("cross-module-signature", n["callee"])
                for i, (_, expected) in enumerate(formal):
                    check(expected, args[i] if i < len(args) else None,
                          n["arguments"][i] if i < len(args) else n, "argument-" + str(i + 1))
                if len(args) > len(formal) and any(t in types for t in args[len(formal):]):
                    issue("extra-arguments", n, status="review")
                return returns
            if any(t in types for t in args) and name != "VALTYPE":
                issue("external-call", n, status="review")
        elif kind == "PareExpList" and len(n["children"]) == 1:
            exprs = n["children"][0]["children"]
            if len(exprs) == 1:
                return infer(exprs[0])
        else:
            for value in n.values():
                if isinstance(value, dict):
                    infer(value)
                elif isinstance(value, list):
                    for child in value:
                        if isinstance(child, dict):
                            infer(child)
        return None

    for module, tree in trees.items():
        if module in summaries:
            issues.extend(summaries[module]["issues"])
            continue
        for fn in tree["children"]:
            if fn["kind"] != "Routine":
                continue
            name = fn["name"]["value"]
            formal = parameters(fn, annotation)
            env = {token["value"]: t for token, t in formal}
            declared, result = signature(module, name)
            if len(signatures[module, name]) > 1:
                issue("multiple-signatures", fn["name"], status="review")
            if declared and declared != [t for _, t in formal] and any(
                    t in types for t in declared + list(env.values())):
                issue("signature", fn["name"])
            for stmt in fn["body"]:
                if stmt["kind"] == "VarDefs" and stmt["children"][0]["kind"] == "LOCAL":
                    for decl in stmt["children"][1]["children"]:
                        key = decl["name"]["value"]
                        env[key] = annotation(decl["types"])
                        if decl["initializer"]:
                            check(env[key], infer(decl["initializer"]), decl["name"], "initializer")
                else:
                    infer(stmt)
    for item in issues:
        src = item.get("source")
        if src:
            item["line"] = (root / src["file"]).read_bytes().count(b"\n", 0, src["start"]) + 1
    return dict(incomplete=True, types=list(types.values()), references=references, issues=issues)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("-D", action="append", default=[])
    parser.add_argument("--level", choices=("off", "warn", "error"), default="off")
    args = parser.parse_args()
    data = dict(incomplete=True, types=[], references=[], issues=[])
    if args.level != "off":
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).resolve()
            build(work)
            data = inspect(work, args.project.resolve(), args.modules, args.D)
    data["level"] = args.level
    print(json.dumps(data, indent=2))
    raise SystemExit(int(args.level == "error" and any(i["status"] == "error" for i in data["issues"])))
