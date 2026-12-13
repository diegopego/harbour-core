"""Verify lexical positions independently from the compiler's event order."""
from pathlib import Path
import shutil
import subprocess
import sys
from bindings import associations, partition, resolve

work, tools = map(Path, sys.argv[1:])
source = Path(__file__).with_suffix(".prg")
project = work / "positions"
project.mkdir()
module = project / source.name
shutil.copyfile(source, module)


def require(ok, evidence):
    if not ok:
        raise RuntimeError(evidence)


def compile_trace():
    return resolve(work, project, module.name, (), source.parents[2] / "include",
                   tools / "harbour")


def output():
    subprocess.run([tools / "hbmk2", module.name, "-quiet", "-q0", "-gtstd",
                    "-opositions"], cwd=project, check=True, timeout=30)
    return subprocess.check_output([project / "positions"], cwd=project, timeout=10).split()


events = compile_trace()
values = associations(events, b"NVALUE")
keys = associations(events, b"CKEY")
targets = {e.owner: e.symbol for e in events if e.kind == b"decl" and e.name == b"NVALUE"}
main, shared = partition(values, targets[b"MAIN"])
require(len(main) == 6 and not shared, values)
adjust, shared = partition(values, targets[b"ADJUST"])
require(len(adjust) == 3 and not shared and main.isdisjoint(adjust), values)
require(any(e.kind == b"fold" for e in events), events)
require(len(keys) == 2 and output() == [b"9", b"9", b"9", b"live"], keys)
raw = module.read_bytes()
for path, start, end in sorted(main | adjust | keys.keys(), reverse=True):
    span = path, start, end
    new = b"nTotal" if span in main else b"nArgument" if span in adjust else b"cSelector"
    raw = raw[:start] + new + raw[end:]
require(b"Adjust( @nTotal )" in raw and b"nArgument := nArgument + 2" in raw, raw)
require(b"nTotal, nTotal, Eval( {|| nTotal } ), &cSelector." in raw, raw)
module.write_bytes(raw)
after = compile_trace()
require(len(associations(after, b"NTOTAL")) == 6, after)
require(len(associations(after, b"NARGUMENT")) == 3, after)
require(output() == [b"9", b"9", b"9", b"live"], raw)
print("OK 11 distinct spans: @, macro delimiters, nested capture and folded assignment")
