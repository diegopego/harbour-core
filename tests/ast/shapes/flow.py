"""Explore explicit return contracts along direct calls in a closed sample."""
import argparse
import json
from pathlib import Path
import tempfile
from collections import defaultdict

from analyze import analyze, compile_probe, LITERALS


def trace(project, spec, work, prepared=None):
    # The original checker validates the literals used in each factory.
    trees = {}
    report = analyze(project, spec, work, trees, prepared)
    report["scope"] = "declared factories and direct calls reachable from entry"
    report["calls"] = []
    issues = report["diagnostics"]
    if issues:
        return report
    targets = defaultdict(list)
    factories = {}
    for module, tree in trees.items():
        for fn in tree["children"]:
            if fn["kind"] == "Routine":
                name = fn["name"]["value"]
                targets[name].append((module, fn))
        for name, contract in spec["modules"][module].items():
            if "$return" in contract:
                factories[module, name.upper()] = contract["$return"]

    active = set()
    visited = {}
    owners = defaultdict(set)

    class Unsupported(Exception):
        pass

    def stop(code, node):
        raise Unsupported(dict(code=code, source=node.get("source"), kind=node.get("kind")))

    def call(caller, callee, args):
        if callee.get("kind") != "Identifier":
            stop("dynamic-call", callee)
        name = callee["value"]
        choices = [(mod, fn) for mod, fn in targets[name]
                   if fn["scopeFlags"] == 1 or (fn["scopeFlags"] == 2 and mod == caller)]
        if len(choices) != 1:
            stop("unresolved-call", callee)
        module, fn = choices[0]
        params = [p for group in fn["parameters"] for p in group["children"] if p["kind"] != "AsType"]
        if len(params) != len(args) or any(p["kind"] != "Identifier" for p in params):
            stop("unsupported-arguments", callee)
        env = dict(zip((p["value"] for p in params), args))
        report["calls"].append(dict(module=module, routine=name, arguments=env.copy(),
                                     source=callee.get("source")))
        contract = spec["modules"][module].get(name, {})
        for param, expected in contract.items():
            if param != "$return" and env.get(param.upper()) != expected:
                stop("argument-contract-mismatch", callee)
        key = (module, name)
        if key in active:
            stop("recursive-call", callee)
        if key in factories:
            body = fn["body"]
            if params or len(body) != 1 or body[0]["kind"] != "Return":
                stop("unsupported-factory", callee)
            return factories[key]
        context = (key, tuple(args))
        if context in visited:
            return visited[context]

        def evaluate(node):
            kind = node["kind"]
            if kind in LITERALS:
                return None
            if kind == "Variable":
                var = node["name"]
                if var["value"] not in env:
                    stop("unbound-variable", var)
                return env[var["value"]]
            if kind == "Call":
                return call(module, node["callee"], [evaluate(x) for x in node["arguments"]])
            if kind == "Array":
                for x in node["children"]:
                    if evaluate(x) is not None:
                        stop("escaping-hash", x)
                return None
            if kind == "VariableAt":
                base, indexes = node["children"]
                shape = evaluate(base)
                if not shape:
                    stop("unknown-receiver", base)
                path = "HASH OF " + shape
                for token in indexes["children"]:
                    if path.startswith("ARRAY OF HASH OF "):
                        if token["kind"] not in ("Integer", "Variable"):
                            stop("unsupported-array-index", token)
                        path = path[len("ARRAY OF "):]
                        continue
                    if not path.startswith("HASH OF "):
                        stop("index-on-scalar", token)
                    shape = path.split()[-1]
                    if token["kind"] != "String":
                        stop("dynamic-key", base.get("name", base))
                    src, field = token.get("source"), token.get("value")
                    if not src or not isinstance(field, str):
                        stop("unlocated-key", token)
                    loc = (src["file"], src["start"], src["end"])
                    if (project / loc[0]).read_bytes()[loc[1]:loc[2]] != field.encode():
                        stop("source-mismatch", token)
                    path = spec["shapes"][shape].get(field)
                    if path is None:
                        stop("unknown-field", token)
                    # Explicitly typed bodies were indexed once by analyze().
                    if not contract:
                        report["fields"].append(dict(module=module, routine=name, shape=shape,
                                                     field=field, type=path, source=src, access="read",
                                                     receiver=base.get("name", base).get("source")))
                if path.startswith("ARRAY OF "):
                    stop("escaping-array", base)
                return path.split()[-1] if path.startswith("HASH OF ") else None
            stop("unsupported-expression", node)

        active.add(key)
        for stmt in fn["body"]:
            if stmt["kind"] == "VarDefs" and stmt["children"][0]["kind"] == "LOCAL":
                for decl in stmt["children"][1]["children"]:
                    local = decl["name"]
                    if local["value"] in env or decl["initializer"] is None:
                        stop("unsupported-local", local)
                    env[local["value"]] = evaluate(decl["initializer"])
            elif stmt["kind"] == "Return" and len(stmt["children"]) == 1:
                result = evaluate(stmt["children"][0])
                active.remove(key)
                visited[context] = result
                return result
            else:
                stop("unsupported-statement", stmt)
        stop("missing-return", fn["name"])

    try:
        call(None, dict(kind="Identifier", value=spec["entry"].upper()), [])
    except Unsupported as err:
        issues.append(err.args[0])
    for field in report["fields"]:
        src = field["source"]
        owners[src["file"], src["start"], src["end"]].add(field["shape"])
    for (file, start, end), shapes in owners.items():
        if len(shapes) > 1:
            issues.append(dict(code="shared-origin", shapes=sorted(shapes),
                               source=dict(file=file, start=start, end=end)))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    path = parser.parse_args().contract.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        compile_probe(work)
        report = trace(path.parent, json.loads(path.read_text()), work)
        print(json.dumps(report, indent=2))
        raise SystemExit(int(bool(report["diagnostics"])))
