"""Execute only controlled fixtures. The macro probe itself never evaluates source."""
from pathlib import Path
import shutil
import subprocess
import sys

from bindings import resolve
from dispatch_analysis import inspect_dispatch

work, tools = (Path(p).resolve() for p in sys.argv[1:])
project = work / "dynamic"
shutil.copytree(Path(__file__).with_name("dynamic"), project, dirs_exist_ok=True)


def build(module, *flags, reject=False):
    result = subprocess.run([tools / "hbmk2", module + ".prg", "-gtstd", "-quiet", "-q0",
                             "-o" + module, *flags], cwd=project, capture_output=True, timeout=30)
    if reject:
        assert result.returncode and b"E0047" in result.stdout + result.stderr, result
    else:
        result.check_returncode()


def run(module, *args):
    return subprocess.check_output([project / module, *args], cwd=project, timeout=10, text=True)


def report(module, name):
    return dict(line.replace(" ", "").split("=", 1) for line in run(module, name).splitlines())


def scan(module):
    tree = {}
    resolve(work, project, module + ".prg", (), Path.cwd() / "include", tools / "harbour", tree=tree)
    result = inspect_dispatch(tree, work)
    assert not result["complete"] and "automaticRename" not in result
    return result["sites"]


for module in ("binding", "objects", "dispatch"):
    build(module)
assert run("binding").split() == ["14", "21", "14", "14"]
assert run("objects").split() == ["28", "35", "35", "35"]
# Invoke() receives a closure, a macro block, a symbol and a scalar object.
build("consumer", "origin.prg", "-knp")
assert run("consumer").split() == ["14", "21", "14", "14", "14", "14", "1004"]
# -kp checks explicit creation. Both implicit writes report HB_MV_PRIVATE_GLOBAL.
build("implicit", "-knp", "-w3", "-es2")
assert run("implicit").split() == ["2", "3", "2", "4"]
build("indirect", "-mt")
assert run("indirect").split() == ["N", "1", "UI", "1", "14", "14"]
build("local", reject=True)
build("local", "-kd")
assert run("local").split() == ["14"]

dynamic = "do-name array array-packed macro-call macro-expression macro-built-block compiled-expression nested-eval header".split()
expected = dict.fromkeys(dynamic, "14")
expected.update({"eval-symbol": "14", "exec-symbol": "14", "eval-name": "ERR1004", "eval-code": "ERR1004", "do-code": "ERR1001",
                 "block-factory": "B", "literal-block": "14", "external": "21"})
assert report("dispatch", "DynOther") == expected
assert report("dispatch", "DynPrice") == dict(expected, external="14")

original = (project / "dispatch.prg").read_text()
for variant, source in (
    ("hidden", original.replace("FUNCTION DynPrice(", "STATIC FUNCTION DynPrice(")),
    ("renamed", original.replace("DynPrice( n )", "NewPrice( n )").replace("DynPrice( x ) },", "NewPrice( x ) },")),
):
    (project / (variant + ".prg")).write_text(source)
    build(variant)
    broken = dict(expected, **dict.fromkeys(dynamic + ["external"], "ERR1001"))
    broken.update({"eval-symbol": "ERR1004", "exec-symbol": "ERR1004"})
    assert report(variant, "DynPrice") == broken

# Repair all known inputs in an isolated copy, including the shared header.
header_text = (project / "dispatch.ch").read_text()
(project / "updated.ch").write_text(header_text.replace("DynPrice", "NewPrice"))
updated = original.replace("dispatch.ch", "updated.ch").replace("DynPrice", "NewPrice")
(project / "updated.prg").write_text(updated.replace('"Dyn" + "Price"', '"New" + "Price"'))
build("updated")
assert report("updated", "NewPrice") == dict(expected, external="14")
assert report("updated", "DynPrice") == dict(expected, external="ERR1001")

indirect = scan("indirect")
assert any(s["mode"] == "thread-start" and s.get("candidate") == "DOUBLEIT" for s in indirect)
assert {"type-expression", "hb_hrbrun", "hb_compilefrombuf"} <= {s["mode"] for s in indirect}
assert any(s["mode"] == "__clsassoctype" for s in scan("origin"))
sites = scan("dispatch")
assert any(s["mode"] == "message-exec" for s in sites)
assert [s["status"] for s in sites if s["mode"] == "do"] == [
    "name-candidate", "non-identifier", "name-candidate", "unresolved"]
header, = [s for s in sites if s.get("stringifiedFrom")]
origin = header["stringifiedFrom"]
assert header["source"]["file"] == "dispatch.ch" and header["candidate"] == "DYNPRICE"
assert (project / origin["file"]).read_bytes()[origin["start"]:origin["end"]] == b"DynPrice"
assert sum(s["status"] == "string-receiver" for s in sites) == 2
assert {s["mode"] for s in sites if s.get("candidate") == "DYNPRICE"} == {
    "do", "array-function", "packed-array", "symbol-lookup"}
assert sum(s["status"] == "symbol-receiver" for s in sites) == 1
macros = [s.get("atScan", s) for s in sites if s["mode"] in ("compile-block", "macro-expression")]
assert len(macros) == 4 and all(s["symbols"] == [{"kind": "function", "name": "DYNPRICE"}] for s in macros)
assert {"array-message", "message", "object-message"} <= {s["mode"] for s in scan("objects") if s.get("candidate") == "PRICE"}

(project / "probe.prg").write_text("""PROCEDURE Main()
   hb_macroBlock( 'o:Run( Calc() )' )
   hb_macroBlock( '"DynPrice(7)"' )
   hb_macroBlock( 'Invalid(' )
   hb_macroBlock( 'hb_MemoWrit("executed.txt","bad")' )
   RETURN
""")
mixed, quoted, invalid, write = scan("probe")
assert {tuple(s.values()) for s in mixed["symbols"]} == {("message", "RUN"), ("function", "CALC")}
assert quoted["symbols"] == [] and invalid["status"] == "invalid-expression"
assert write["symbols"] and not (work / "executed.txt").exists()
print("Dynamic calls: VM, macro compiler, .ch, visibility and incomplete rename passed")
