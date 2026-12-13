"""Exercise inherited methods, shared commands, nested closures and ::data."""
from pathlib import Path
import shutil
import subprocess
import sys
from bindings import associations, partition, resolve

work, tools = map(Path, sys.argv[1:])
sources = Path(__file__).with_name("classes")
project = work / "classes"
include = sources.parents[2] / "include"
shutil.copytree(sources, project)
for header in ("hbclass.ch", "hboo.ch"):
    shutil.copyfile(include / header, project / header)
module = project / "reader.prg"
rules = project / "reader.ch"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def compile_trace(verify=False):
    return resolve(work, project, module.name, (), include,
                   tools / "harbour" if verify else None)


def candidates():
    origins, spans = {}, set()
    trace = subprocess.check_output([work / "origins", module.name], cwd=project)
    for row in trace.splitlines():
        kind, key, *args = row.split(b"\t")
        if kind == b"src":
            origins[key] = args
        elif kind == b"id" and args[0].upper() == b"CNOME":
            file, line, column, length = origins[key]
            path = project / file.decode()
            require(path in (module, rules), path)
            raw = path.read_bytes()
            start = sum(map(len, raw.splitlines(True)[:int(line)-1])) + int(column)
            end = start + int(length)
            require(raw[start:end] == args[0], row)
            spans.add((path, start, end))
    return spans


def output():
    subprocess.run([tools / "hbmk2", module.name, "-quiet", "-q0", "-w0",
                    "-gtstd", "-oreader"], cwd=project, check=True, timeout=30)
    result = subprocess.check_output([project / "reader"], cwd=project, timeout=10)
    return [line.rstrip() for line in result.splitlines()]


def rename(own):
    for path, start, end in sorted(own, reverse=True):
        data = path.read_bytes()
        path.write_bytes(data[:start] + b"cChildName" + data[end:])


def plan():
    events = compile_trace(True)
    targets = {e.symbol for e in events if e.owner == b"CHILDREADER_READCHILD"
               and e.name == b"CNOME" and e.symbol}
    require(len(targets) == 1, targets)
    target = targets.pop()
    origins = associations(candidates(), compile_trace)
    own, shared = partition(origins, target)
    require(sum(e.symbol == target for group in origins.values() for e in group) ==
            sum(e.symbol == target for e in events), "lost child references")
    require(all(s[0] == module for s in own), own)
    return own, shared, origins


baseline = [b"parent field"] * 2 + [b"block"] + [b"child field"] * 2
require(output() == baseline, "baseline")
own, shared, origins = plan()
require(len(own) == 2 and len(shared) == 1, (own, shared))
common = next(iter(shared))
require(common[0] == rules and len(origins[common]) == 2 and
        all(e.scope == 1 and e.slot < 0 for e in origins[common]) and
        len({e.symbol for e in origins[common]}) == 2, origins[common])
print("BLOCK reader.ch: same origin captures different locals in parent and child")
# Demonstrate the rejected change only in the sandbox.
rename(own)
lost = [e for e in compile_trace(True) if e.owner == b"CHILDREADER_READCHILD"
        and e.name == b"CNOME"]
require(sorted(e.scope for e in lost) == [0, 2], lost)
require(output() == baseline[:-1] + [b"dynamic field"], "unexpected fallback")
# Positive control: make the hidden dependency explicit in the fixture.
module.write_bytes((sources / module.name).read_bytes().replace(
    b"READ HIDDEN", b"READ HIDDEN cNome"))
rules.write_bytes(rules.read_bytes().replace(b"READ HIDDEN =>", b"READ HIDDEN <v> =>")
                  .replace(b"{|| cNome }", b"{|| <v> }"))
require(output() == baseline, "explicit command")
own, shared, _ = plan()
require(len(own) == 3 and not shared, (own, shared))
rename(own)
after = compile_trace(True)
require(sum(e.name == b"CCHILDNAME" and e.scope == 1 for e in after) == 2, after)
require(output() == baseline, "changed output")
require(b"{| cNome | cNome }" in module.read_bytes(), "shadowed parameter edited")
require(rules.read_bytes().count(b"::cNome") == 2, rules)
print("OK hbclass.ch: child local renamed, parent, ::Super and ::cNome preserved")
