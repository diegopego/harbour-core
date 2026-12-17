"""Read-only study of UHttpd:Run and the eshop caller. No field list as input."""
from pathlib import Path
from decimal import Decimal
import json
import tempfile

from analyze import ROOT, LITERALS, compile_probe, resolve

PROJECT = ROOT / "contrib/hbhttpd"
TYPES = {**LITERALS, "Hash": "HASH", "CodeBlock": "BLOCK"}


class Unsupported(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise Unsupported(reason)


def expr(n):
    """Compare expression structure, discarding source offsets and grouping."""
    k = n["kind"]
    if k == "Identifier":
        return n["value"]
    if k == "Variable":
        return ("var", expr(n["name"]))
    if k == "Message":
        return ("msg", expr(n["receiver"]), expr(n["selector"]))
    if k == "Call":
        return ("call", expr(n["callee"]), *(expr(a) for a in n["arguments"]))
    if k in ("Binary", "Assignment"):
        return (n["operator"], expr(n["left"]), expr(n["right"]))
    if k == "Unary" and not n["postfix"]:
        return (n["operator"], expr(n["operand"]))
    if k in ("PareExpList", "ExpList", "IndexList", "Return") and len(n["children"]) == 1:
        return expr(n["children"][0])
    if k == "VariableAt":
        return ("at", *(expr(x) for x in n["children"]))
    return (k, n.get("value"))


def routine(tree, name):
    found = [n for n in tree["children"] if n["kind"] == "Routine" and n["name"]["value"] == name]
    require(len(found) == 1, "ambiguous or missing " + name)
    return found[0]


def defaults(core):
    fn = routine(core, "UHTTPD_RUN")
    params = [p for group in fn["parameters"] for p in group["children"]]
    require(len(params) == 1, "expected one configuration parameter")
    target = ("msg", ("var", "SELF"), "HCONFIG")
    found = [(i, s) for i, s in enumerate(fn["body"]) if s["kind"] == "Assignment"
             and s["operator"] == ":=" and expr(s["left"]) == target]
    require(len(found) == 1, "expected one configuration initializer")
    i, init = found[0]
    require(i + 1 < len(fn["body"]), "missing validation loop")
    loop = fn["body"][i + 1]
    require(loop["kind"] == "ForEach" and len(loop["variables"]) == 1 and
            [expr(c) for c in loop["collections"]] == [("var", expr(params[0]))],
            "expected iteration over the incoming configuration")
    value = ("var", expr(loop["variables"][0]))
    key = ("msg", value, "__ENUMKEY")
    slot = ("at", target, key)
    require(len(loop["body"]) == 2, "unexpected loop body")
    guard, store = loop["body"]
    require(guard["kind"] == "If" and len(guard["branches"]) == 1, "unexpected guard")
    branch = guard["branches"][0]
    expected = ("OR", ("NOT", ("call", "HB_HHASKEY", target, key)),
                ("NOT", ("==", ("call", "VALTYPE", value), ("call", "VALTYPE", slot))))
    require(expr(branch["condition"]) == expected, "key or type validation changed")
    require([s["kind"] for s in branch["body"]] == ["Assignment", "Return"]
            and expr(branch["body"][-1]) == ("False", None), "missing failure return")
    require(expr(store) == (":=", slot, value), "validated entry differs from stored entry")
    return init["right"], fn["body"][i + 2:]


def ranges(statements, schema):
    """Recognize a top-level rejection of x < lower OR x > upper."""
    result = {}
    for stmt in statements:
        if stmt["kind"] != "If" or len(stmt["branches"]) != 1:
            continue
        branch = stmt["branches"][0]
        if not branch["body"] or expr(branch["body"][-1]) != ("False", None) or branch["body"][-1]["kind"] != "Return":
            continue
        guard = expr(branch["condition"])
        if guard[0] != "OR":
            continue
        low, high = guard[1:]
        if low[0] != "<" or high[0] != ">" or low[1] != high[1]:
            continue
        slot = low[1]
        if slot[:2] != ("at", ("msg", ("var", "SELF"), "HCONFIG")) or slot[2][0] != "String":
            continue
        key = slot[2][1]
        require(schema.get(key, {}).get("type") == "NUMERIC", "range without numeric option")
        require(low[2][0] == high[2][0] == "Integer" and key not in result, "unsupported range")
        result[key] = [int(low[2][1]), int(high[2][1])]
    return result


def supplied(core, client):
    factory = routine(core, "UHTTPDNEW")["body"]
    require(len(factory) == 1 and factory[0]["kind"] == "Return" and
            expr(factory[0]) == ("call", "UHTTPD"), "unknown factory")
    body = routine(client, "MAIN")["body"]
    matches = [(i, s) for i, s in enumerate(body) if s["kind"] == "Assignment"
               and s["operator"] == ":=" and s["left"]["kind"] == "Variable"
               and expr(s["right"]) == ("call", "UHTTPDNEW")]
    require(len(matches) == 1, "unknown server receiver")
    i, init = matches[0]
    require(0 < i < len(body) - 1 and body[i + 1]["kind"] == "If", "unexpected call sequence")
    condition = body[i + 1]["branches"][0]["condition"]
    require(condition["kind"] == "Unary" and condition["operator"] == "NOT", "expected !Run")
    call = condition["operand"]
    require(call["kind"] == "MethodCall" and len(call["arguments"]) == 1 and
            expr(call["callee"]) == ("msg", expr(init["left"]), "RUN"), "unknown Run target")
    # One narrow reaching definition in the fixture: QOut( ..., nPort := 8002 ).
    prior = body[i - 1]
    env = {}
    if prior["kind"] == "Call" and expr(prior["callee"]) == "QOUT" and prior["arguments"]:
        arg = prior["arguments"][-1]
        if arg["kind"] == "Assignment" and arg["operator"] == ":=" and arg["left"]["kind"] == "Variable":
            env[expr(arg["left"])] = arg["right"]
    return call["arguments"][0], env


def entries(literal, env):
    require(literal["kind"] == "Hash", "expected literal hash")
    result = {}
    for pair in literal["children"]:
        key, val = pair["key"], pair["value"]
        require(key["kind"] == "String" and "source" in key and "value" in key, "dynamic key")
        name = key["value"]
        require(name not in result, "duplicate key " + name)
        if val["kind"] == "Variable":
            val = env.get(expr(val), val)
        kind = TYPES.get(val["kind"])
        result[name] = dict(type=kind, source=key["source"])
        if kind == "NUMERIC":
            result[name]["number"] = val["value"]
    return result


def inspect(core, client):
    initializer, tail = defaults(core)
    schema = entries(initializer, {})
    limits = ranges(tail, schema)
    options, env = supplied(core, client)
    incoming = entries(options, env)
    diagnostics = []
    for key, item in incoming.items():
        if key not in schema:
            reason = "unknown-key"
        elif not item["type"] or not schema[key]["type"]:
            reason = "unknown-type"
        elif item["type"] != schema[key]["type"]:
            reason = "wrong-type"
        elif key in limits and not limits[key][0] <= Decimal(item["number"]) <= limits[key][1]:
            reason = "out-of-range"
        else:
            continue
        diagnostics.append(dict(code=reason, key=key, source=item["source"]))
    return dict(defaults=schema, ranges=limits, supplied=incoming, omitted=sorted(schema.keys() - incoming.keys()),
                diagnostics=diagnostics)


def parse(work, project, module):
    tree = {}
    resolve(work, project, module, (), ROOT / "include", ROOT / "bin/linux/gcc/harbour",
            extra=[ROOT / "contrib/hbssl"], tree=tree)
    return tree


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        compile_probe(work)
        report = inspect(parse(work, PROJECT, "core.prg"), parse(work, PROJECT, "tests/eshop.prg"))
        print(json.dumps(report, indent=2))
        raise SystemExit(int(bool(report["diagnostics"])))
