import json
from pathlib import Path
import re
import subprocess
import sys

from render import render

lab = Path(__file__).resolve().parent
root = lab.parents[2]
sys.path.insert(0, str(lab.parent / "66-70-dispatch"))
from public import Project, overlay, run, build, digest, check
from diagnostics import MACROS, boundaries

area, cli, client = map(Path, sys.argv[1:])
official = subprocess.check_output(["git", "-C", root, "show",
    "4b1fbdf964b8520ccd3a03d710512e50df682f53:include/hbpcode.h"])
assert official == (root / "include/hbpcode.h").read_bytes()
names = re.findall(rb"^\s*(HB_P_\w+)(?: = 0)?,", official, re.M)
actual = {i for i, name in enumerate(names) if name.startswith(b"HB_P_MACRO")}
assert len(names) == 181 and actual == MACROS and actual != MACROS | {104}
assert next(boundaries({}))[0] == "coverage.instrumentation"
source = area / "cases"
source.mkdir()
for file in ("local.prg", "dynamic.prg"):
    (source / file).write_bytes((lab.parent / "71-75-refactor/fixtures" / file).read_bytes())
(source / "encoding.prg").write_bytes((source / "local.prg").read_bytes() + b"//\xff\n")
(source / "variable.prg").write_text("FUNCTION Test()\n   LOCAL nStart := 1\n   RETURN m->Other + nStart\n")
(source / "operand.prg").write_text("FUNCTION Test()\n   LOCAL nStart := 1\n   STATIC s\n   RETURN Other( @s, nStart )\n")
(source / "recipe.prg").write_text('#ifndef HB_COMPAT_C53\n#include "missing.ch"\n#endif\nFUNCTION Test()\n   LOCAL nStart := 1\n   RETURN nStart\n')
out = {}
for name, code in [("local", None), ("shadow", "conflict.name"), ("dynamic", "dynamic.macro"),
                   ("encoding", "interface.utf8"), ("variable", "dynamic.variable"),
                   ("operand", None), ("recipe", None), ("incomplete", "profile.incomplete")]:
    file = {"shadow":"local", "incomplete":"recipe"}.get(name, name) + ".prg"
    p = Project(area, source, name, cli, client, [file], ["--without-c53"] if name in ("shadow","incomplete") else [])
    index = p.ask("index")
    args = ["rename", "--at", file, "5" if file == "recipe.prg" else "2", "10", "--to"]
    page = p.ask(*args, "nTotal")
    assert page.get("rule") == code, page
    if name == "operand":
        assert any(k == "coverage.opcode" and any(x["opcode"] == 104 for x in facts)
                   for k, _, facts in page["boundaries"])
    if name == "local":
        assert p.ask(*args, "x"*32)["rule"] == "interface.identifier"
        assert p.ask(*args, "nTotal", "--limit", "2")["rule"] == "interface.page"
    out[name] = page
p = Project(area, lab.parent / "66-70-dispatch/fixtures", "trace", cli, client, ["dispatch.prg","provider.prg"])
p.ask("index")
overlay(area)
trace = run(build(area, p.source))
trace["inputs"] = {f.name: digest(f) for f in p.source.iterdir() if f.suffix in (".prg",".ch")}
check(trace)
page = p.compare("Result", p.attach(area / "trace.json", "Result", trace, "vm"))
same = [r["occurrence_candidates"] for r in page["rows"] if r["kind"] == "observed" and r["evidence"]["line"] == 13]
assert len(same) == 2 and same[0] == same[1] and len(same[0]) == 2, same
out["tree"] = render(page)
out["events"] = [r for r in page["rows"] if r["kind"] == "observed"]
out["scope"] = page["entry"]["scope"]
print(json.dumps(out, indent=2, ensure_ascii=False).replace(str(area), "$AREA").replace(str(root), "$CORE"))
