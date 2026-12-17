"""Experimental, read-only shape index over the Harbour parser probe."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
from bindings import resolve

LITERALS = {"Integer": "NUMERIC", "Double": "NUMERIC", "String": "CHARACTER",
            "True": "LOGICAL", "False": "LOGICAL", "Nil": "NIL"}


def compile_probe(work):
    subprocess.run(["sh", "tests/ast/build-probe.sh", work, "--shapes"], cwd=ROOT, check=True)


def analyze(project, spec, work, trees=None, prepared=None):
    shapes = spec["shapes"]
    fields, issues = [], []
    origins = defaultdict(set)
    for fieldspec in shapes.values():
        if any(t not in LITERALS.values() and not (
                t.startswith(("HASH OF ", "ARRAY OF HASH OF ")) and t.split()[-1] in shapes)
               for t in fieldspec.values()):
            raise ValueError("unknown scalar type")
    for module, signatures in spec["modules"].items():
        if prepared is None:
            tree = {}
            resolve(work, project, module, (), ROOT / "include", ROOT / "bin/linux/gcc/harbour", tree=tree)
        else:
            tree = prepared[module]
        if trees is not None:
            trees[module] = tree
        for routine, params in signatures.items():
            fn, = [f for f in tree["children"] if f["kind"] == "Routine" and
                   f["name"]["value"] == routine.upper()]
            declared = {p["value"] for group in fn["parameters"] for p in group["children"]
                        if p["kind"] == "Identifier"}
            result = params.get("$return")
            if "$return" in params and result not in shapes:
                raise ValueError(result)
            env = {k.upper(): v for k, v in params.items() if k != "$return"}
            if len(env) + int("$return" in params) != len(params) or not env.keys() <= declared or not set(env.values()) <= shapes.keys():
                raise ValueError((module, routine, params))

            def issue(code, source=None, **extra):
                issues.append(dict(code=code, module=module, routine=routine, source=source, **extra))

            def record(shape, key, receiver, write):
                if key["kind"] != "String" or "value" not in key:
                    issue("dynamic-key", receiver, shape=shape)
                    return
                field, src = key["value"], key.get("source")
                if not src:
                    issue("unlocated-key", receiver, shape=shape)
                    return
                loc = (src["file"], src["start"], src["end"])
                raw = (project / loc[0]).read_bytes()
                if raw[loc[1]:loc[2]] != field.encode():
                    issue("source-mismatch", src)
                    return
                origins[loc].add(shape)
                expected = shapes[shape].get(field)
                if expected is None:
                    issue("unknown-field", src, shape=shape, field=field)
                    return
                fields.append(dict(module=module, routine=routine, shape=shape, field=field,
                                   type=expected, source=src, receiver=receiver, access="write" if write else "read"))
                if write:
                    if expected.startswith("HASH OF "):
                        constructor(write, expected.split()[-1])
                    elif expected.startswith("ARRAY OF HASH OF "):
                        if write["kind"] != "Array":
                            issue("expected-array", src)
                        else:
                            for element in write["children"]:
                                constructor(element, expected.split()[-1])
                    else:
                        actual = LITERALS.get(write["kind"])
                        if actual != expected:
                            issue("wrong-type" if actual else "unknown-type", src,
                                  expected=expected, actual=actual)
                return expected

            def constructor(node, owner):
                if node["kind"] != "Hash":
                    issue("unknown-result")
                    return
                seen = set()
                for pair in node["children"]:
                    key = pair["key"]
                    field = key.get("value") if key["kind"] == "String" else None
                    if field in seen:
                        issue("duplicate-field", key.get("source"))
                    seen.add(field)
                    record(owner, key, None, pair["value"])
                for missing in sorted(shapes[owner].keys() - seen):
                    issue("missing-field", field=missing, shape=owner)

            def visit(node, write=None):
                kind = node["kind"]
                if kind == "VariableAt":
                    base, indexes = node["children"]
                    keys = indexes["children"]
                    if base["kind"] != "Variable" or not keys:
                        issue("unsupported-index")
                        return
                    name = base["name"]
                    shape = env.get(name["value"])
                    if not shape:
                        issue("unknown-receiver", name.get("source"))
                        return
                    path = "HASH OF " + shape
                    for index, key in enumerate(keys):
                        last = index + 1 == len(keys)
                        if path.startswith("ARRAY OF HASH OF "):
                            if key["kind"] not in ("Integer", "Variable"):
                                issue("unsupported-array-index", name.get("source"))
                                return
                            if last and write:
                                constructor(write, path.split()[-1])
                            path = path[len("ARRAY OF "):]
                        elif path.startswith("HASH OF "):
                            path = record(path.split()[-1], key, name.get("source"),
                                          write if last else None)
                            if path is None:
                                return
                        else:
                            issue("index-on-scalar", name.get("source"))
                            return
                elif kind == "Variable":
                    if node["name"]["value"] in env:
                        issue("escaping-hash", node["name"].get("source"))
                elif kind in ("Array", "Return"):
                    for child in node["children"]:
                        visit(child)
                elif kind not in LITERALS:
                    issue("unsupported-expression", kind=kind)

            for stmt in fn["body"]:
                kind = stmt["kind"]
                if kind == "VarDefs" and stmt["children"][0]["kind"] == "LOCAL":
                    for decl in stmt["children"][1]["children"]:
                        init = decl["initializer"]
                        if init and init["kind"] == "Variable" and init["name"]["value"] in env:
                            env[decl["name"]["value"]] = env[init["name"]["value"]]
                        elif init:
                            visit(init)
                elif kind == "Assignment" and stmt["operator"] == ":=" and stmt["left"]["kind"] == "VariableAt":
                    visit(stmt["left"], stmt["right"])
                    visit(stmt["right"])
                elif kind == "Return":
                    if result:
                        constructor(stmt["children"][0], result)
                    else:
                        visit(stmt)
                else:
                    issue("unsupported-statement", kind=kind)
                    break  # No assumptions about bindings beyond this point.
    for (file, start, end), owners in origins.items():
        if len(owners) > 1:
            issues.append(dict(code="shared-origin", shapes=sorted(owners),
                               source=dict(file=file, start=start, end=end)))
    return dict(fields=fields, diagnostics=issues, scope="listed routines only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        compile_probe(work)
        report = analyze(args.contract.resolve().parent, json.loads(args.contract.read_text()), work)
        print(json.dumps(report, indent=2))
        sys.exit(int(bool(report["diagnostics"])))
