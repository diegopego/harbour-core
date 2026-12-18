"""Verify exported syntax after the compiler has exited, including HRB parity."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

from bindings import resolve
from syntax_tree import parse, reduce_node

work, tools = map(Path, sys.argv[1:])
fixtures = Path(__file__).resolve().parent
root = fixtures.parents[1]


def check(condition, evidence):
    if not condition:
        raise RuntimeError(evidence)


def compile_tree(path, *flags):
    tree = {}
    resolve(work, path.parent, path.name, flags, root / "include",
            tools / "harbour", tree=tree)
    # Reopen from disk rather than testing in-memory objects only.
    out = work / "snapshot.json"
    out.write_text(json.dumps(tree, allow_nan=False))
    obj = json.loads(out.read_text())
    check(obj["kind"] == "Module", path)
    return obj


def walk(item):
    if isinstance(item, dict):
        if "kind" in item:
            yield item
        for child in item.values():
            yield from walk(child)
    elif isinstance(item, list):
        for child in item:
            yield from walk(child)


def nodes(tree, kind):
    return [n for n in walk(tree) if n["kind"] == kind]


loops = compile_tree(fixtures / "branches/loops.prg")
outer, inner, empty = nodes(loops, "ForEach")
check(outer["descending"] and not inner["descending"] and not empty["descending"], loops)
check([v["value"] for v in outer["variables"]] == ["X", "K"], outer)
check([v["name"]["value"] for v in outer["collections"]] == ["AVALUES", "AKEYS"], outer)
check(outer["body"] == [inner] and not empty["body"], loops)
check(inner["collections"][0]["children"][0]["operator"] == "+", inner)
# Simulate a changed production with a different ordering and size.
rhs = [dict(kind="LoopBody", body=[], end=None), None,
       dict(kind="ForArgs", children=["items"]), dict(kind="ForList", children=["x"])]
projected = reduce_node("ForEach", rhs, (3, 2, -1, 0))
check(projected["variables"] == ["x"] and projected["collections"] == ["items"], projected)
for record in (None, (2, 3, 1, 0), (3, 3, 1, 0), (3, 2, 0, 0), (3, 2, 1, 4)):
    try:
        reduce_node("ForEach", rhs, record)
    except ValueError:
        continue
    raise RuntimeError(("accepted invalid FOR EACH record", record))

flow = compile_tree(fixtures / "branches/flow.prg")
seq, = nodes(flow, "Sequence")
loop, = seq["body"]
check(loop["kind"] == "ForEach" and not loop["descending"], loop)
condition, = loop["body"]
a, b, c = condition["branches"]
check(a["condition"]["operator"] == ">" and b["condition"]["operator"] == "==" and
      c["condition"] is None and c["body"][0]["kind"] == "Break", condition)
check(seq["recover"]["target"]["value"] == "OERROR" and
      seq["always"]["body"][0]["arguments"][0]["value"] == "done", seq)
call = a["body"][0]
check(call["callee"]["source"]["file"] == "flow.ch", call)
arg, label, _ = call["arguments"]
check(arg["callee"]["value"] == "EVAL" and label["value"] == "nItem" and
      label["stringifiedFrom"] == arg["arguments"][1]["name"]["source"] and
      "source" not in label and label["stringifiedFrom"]["file"] == "flow.prg", label)
array, = nodes(flow, "Array")
expr = array["children"][0]
check(expr["operator"] == "+" and expr["right"]["operator"] == "*", expr)
runtime = work / "runtime"
shutil.copytree(fixtures / "branches", runtime)
subprocess.run([tools / "hbmk2", "flow.prg", "-quiet", "-q0", "-gtstd", "-oflow"],
               cwd=runtime, check=True, timeout=30)
output = subprocess.check_output([runtime / "flow"], cwd=runtime, timeout=10)
check(output.split() == [b"28", b"nItem", b"zero", b"stop", b"done"], output)

positions = compile_tree(fixtures / "positions.prg")
assign = positions["children"][-1]["body"][0]
check(assign["kind"] == "Assignment" and assign["operator"] == ":=" and
      assign["right"]["operator"] == "+" and
      assign["left"]["name"]["source"] != assign["right"]["left"]["name"]["source"], assign)
check(len(nodes(positions, "ByReference")) == 1, "missing reference")
classes = compile_tree(fixtures / "classes/reader.prg")
check(any(nodes(n["body"], "CodeBlock") for n in nodes(classes, "CodeBlock")), "nested block")
check(any(m["selector"].get("value") == "SUPER" for m in nodes(classes, "Message")), "super")
check(any(m["selector"].get("value") == "CNOME" and
          m["selector"]["source"]["file"] == "reader.ch" for m in nodes(classes, "Message")), "field")
for flags in [(), ("AUDIT", "IMPLICIT_READ")]:
    main = compile_tree(fixtures / "complex/main.prg", *flags)
    check(len(nodes(main, "MacroVariable")) == len(nodes(main, "AliasVar")) == 1, "macro/alias")
    check(sum("stringifiedFrom" in n for n in nodes(main, "String")) == int(bool(flags)), flags)

for invalid in (b"", b"reduce\tMain\t1\n", b"accepted\n"):
    try:
        parse(invalid, runtime, None)
    except ValueError:
        continue
    raise RuntimeError("accepted a broken trace")
print("OK AST: nested calls, shared rules, control flow, pre-optimization and runtime")
files = sorted((root / "utils/hbtest").glob("*.prg"))
check(files, "missing hbtest modules")
for file in files:
    compile_tree(file)
print("OK AST round-trip and identical HRBs for", len(files), "hbtest modules")
