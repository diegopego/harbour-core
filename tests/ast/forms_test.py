"""Compare emitted macro instructions, observable results and compiler bindings."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
from bindings import associations, partition, resolve
from dispatch_analysis import inspect_dispatch

work, tools = (Path(p).resolve() for p in sys.argv[1:])
src = Path(__file__).with_name("forms")
root = src.parents[2]
project = work / "forms"
shutil.copytree(src, project)
module = project / "forms.prg"


def run(*cmd):
    return subprocess.check_output(cmd, cwd=project, timeout=20)


def forms(*flags):
    run(tools / "hbmk2", module.name, "calls.c", "-gtstd", "-q0", "-quiet", *flags)
    return run(project / "forms").decode().splitlines()


def trace():
    tree = {}
    events = resolve(work, project, module.name, (), root / "include", tools / "harbour", tree=tree)
    return events, inspect_dispatch(tree, work)["sites"]


expected = (src / "expected.txt").read_text().splitlines()
assert forms("-kx") == expected
assert forms("-kx", "-km") == [s.replace("string=value1", "string=&cRoot.1") for s in expected]
for flag, count in (("-kx", b"2"), ("-kx-", b"1449")):
    run(tools / "hbmk2", "dialect.prg", "-gtstd", "-q0", "-quiet", flag)
    assert run(project / "dialect").split() == [count, b"14", b"U", b"B", b"14"]

# Detect newly introduced instructions rather than hardcoding a total.
run(tools / "harbour", module.name, "-n", "-q0", "-kx", "-gc2")
opcodes = set(re.findall(r"^\s*(HB_P_MACRO[A-Z]+),", (root / "include/hbpcode.h").read_text(), re.M))
emitted = set(re.findall(r"^\s*(HB_P_MACRO[A-Z]+),", (project / "forms.c").read_text(), re.M))
assert opcodes and emitted == opcodes, (opcodes - emitted, emitted - opcodes)

# Only rename the local carrying a value, not the symbol selected by that value.
events, sites = trace()
edits = {}
renames = {b"NSEED": b"nStart", b"BCALC": b"bCompute", b"CFN": b"cFunction",
           b"CCODE": b"cFormula", b"CKEY": b"cSelector", b"CMSG": b"cProperty",
           b"CAREA": b"cSource", b"CFIELD": b"cColumn"}
for old, new in renames.items():
    decl, = [e for e in events if e.kind == b"decl" and e.owner == b"MAIN" and e.name == old]
    own, shared = partition(associations(events, old), decl.symbol)
    assert own and not shared and not own.intersection(edits)
    for span in own:
        assert span[0] == module and module.read_bytes()[span[1]:span[2]].upper() == old
        edits[span] = new
raw = module.read_bytes()
for (_, start, end), replacement in sorted(edits.items(), reverse=True):
    raw = raw[:start] + replacement + raw[end:]
for fragment in (b"{|nSeed| nSeed }", b"TryByRef( bCalc )\n   LOCAL", b"@&cSelector",
                 b"&cFunction.( 7 )", b"DO &cFunction WITH", b"&cSource.->&cColumn",
                 b"RUN BLOCK Twice( nStart )", b'o:&cProperty', b'cFormula := "Twice(7)"'):
    assert fragment in raw, fragment
module.write_bytes(raw)
after, changed = trace()
assert forms("-kx") == expected
for report, key, function in ((sites, "CKEY", "CFN"), (changed, "CSELECTOR", "CFUNCTION")):
    roles = {s["mode"] for s in report}
    assert {"macro-declaration", "macro-write", "macro-update", "macro-reference",
            "macro-alias", "macro-aliased-name", "composed-text", "possible-string-substitution",
            "callback-aeval", "callback-dbeval", "callback-hb_heval"} <= roles
    assert {s.get("candidate") for s in report if s["mode"] == "macro-declaration"} == {"LATEVAR", "GLOBALVAR"}
    for mode, variable, target in (("macro-write", key, "VALUE"), ("macro-reference", key, "VALUE"),
                                   ("macro-name", function, "TWICE"), ("macro-procedure", function, "TWICE")):
        assert any(s["mode"] == mode and s.get("candidate") == target and
                   s.get("inputVariable", {}).get("name") == variable for s in report), mode
for old, new in renames.items():
    assert not any(e.symbol and e.owner == b"MAIN" and e.name == old for e in after)
    assert len(associations(after, new.upper())) == list(edits.values()).count(new)
assert (src / "forms.ch").read_bytes() == (project / "forms.ch").read_bytes()
print(f"OK {len(expected)} results, {len(emitted)} macro opcodes, {len(edits)} edits in {len(renames)} locals")
