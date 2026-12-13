"""Integration oracle for the bundled two-module fixture. Never edits the checkout."""
from pathlib import Path
from collections import Counter
import shutil
import subprocess
import sys

work, tools = map(Path, sys.argv[1:])
sources = Path(__file__).with_name("complex")
project = work / "project"
profiles = [(), ("AUDIT",), ("IMPLICIT_READ",), ("AUDIT", "IMPLICIT_READ"),
            ("OTHER_AUDIT",)]
modules = ("main.prg", "other.prg")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run(*args):
    return subprocess.check_output(args, cwd=project, timeout=30)


def restore():
    shutil.copytree(sources, project, dirs_exist_ok=True)


def trace(module, flags):
    edges = []
    locations, names, transformed = {}, [], set()
    for record in run(work / "origins", module, *flags).splitlines():
        kind, key, *fields = record.split(b"\t")
        if kind == b"src":
            file, line, col, length = fields
            path = project / file.decode()
            lines = path.read_bytes().splitlines(keepends=True)
            start = sum(map(len, lines[:int(line)-1])) + int(col)
            locations[key] = path, start, start + int(length)
        elif kind == b"rule":
            rule_type, use = fields
            edges.append((rule_type, locations[key], locations[use]))
        elif kind == b"transformed":
            transformed.add(locations[key])
        elif kind == b"id":
            if key == b"0":
                require(fields == [b"line"], record)
                continue
            path, start, end = locations[key]
            require(path.read_bytes()[start:end] == fields[0], record)
            names.append((fields[0].lower(), locations[key]))
        else:
            raise ValueError(record)
    return names, transformed, edges


def edit(spans, new):
    for path, start, end in sorted(set(spans), reverse=True):
        raw = path.read_bytes()
        path.write_bytes(raw[:start] + new + raw[end:])


def execute(flags):
    run(tools / "hbmk2", *modules, *("-d" + f for f in flags),
        "-gtstd", "-quiet", "-q0", "-oexample")
    lines = [line.rstrip() for line in run(project / "example").splitlines()]
    require(lines[0] == b"REGISTRE", lines)
    return lines[1:]


restore()
calls, hidden, local = set(), set(), set()
baseline = {}
for flags in profiles:
    first, transformed, _ = trace(modules[0], flags)
    second, _, _ = trace(modules[1], flags)
    refs = [s for name, s in first + second if name == b"emitvalue"]
    require(len(refs) == 3, refs)
    calls.update(refs)
    # This fixture deliberately has one local cNome in the first module.
    # No general Harbour scope resolution is assumed here.
    decl = [s for i, (name, s) in enumerate(first)
            if name == b"cnome" and first[i-1][0] == b"local"]
    reads = Counter(s for name, s in first if name == b"cnome")
    repeated = [s for s, count in reads.items() if count == 2]
    require(len(decl) == len(repeated) == 1, reads)
    local.update(decl + repeated)
    implicit = {s for s in reads if s[0].suffix == ".ch"}
    consumers = {s for name, s in second if name == b"cnome"}
    require(implicit <= consumers, "expected shared header reference")
    hidden.update(implicit)
    audit, capture = "AUDIT" in flags, "IMPLICIT_READ" in flags
    require(bool(transformed.intersection(repeated)) == audit, flags)
    require(bool(implicit) == capture, flags)
    baseline[flags] = execute(flags)
    expected = [b"first first " + (b"cNoMe" if audit else b"fixed") + b" cNome",
                b"first" if capture else b"fixed", b"dynamic dynamic",
                b"second second " + (b"cNome" if audit or "OTHER_AUDIT" in flags
                                     else b"fixed") + b" other",
                b"second" if capture else b"fixed"]
    require(baseline[flags] == expected, (flags, baseline[flags]))
    reasons = []
    if transformed.intersection(repeated):
        reasons.append("stringified")
    if implicit:
        reasons.append("shared capture")
    print(flags, "BLOCK " + ", ".join(reasons) if reasons else "no observed conflict")

require(len(local) == 2 and len(hidden) == 1, (local, hidden))
require(Counter(s[0].name for s in calls) == {"main.prg": 1, "emit.ch": 2}, calls)
# Force rejected edits in a disposable copy to prove each hazard at runtime.
edit(local, b"cCliente")
for flags in profiles:
    expected = list(baseline[flags])
    if "AUDIT" in flags:
        expected[0] = b"first first cCliente cNome"
    if "IMPLICIT_READ" in flags:
        expected[1] = b"dynamic"
    require(execute(flags) == expected, flags)
edit(hidden, b"cCliente")
# A naive header repair breaks Other(). The fixture has a dynamic fallback
# so the error can be checked without triggering an interactive error dialog.
out = execute(("IMPLICIT_READ",))
require(out[1] == b"first" and out[4] == b"wrong", out)
restore()
edit(calls, b"WriteReport")
for flags in profiles:
    require(execute(flags) == baseline[flags], flags)
    for module in modules:
        names, _, _ = trace(module, flags)
        require(sum(n == b"writereport" for n, _ in names) ==
                (2 if module == modules[0] else 1), flags)
        require(all(n != b"emitvalue" for n, _ in names), flags)
print("OK shared .ch rename: 3 distinct edits, 5 profiles, 2 modules")

# Select the command by its definition, not by spelling. A second command
# sharing its first keyword must survive. The translation use is in rules.ch.
restore()


def spelling(span):
    path, start, end = span
    return path.read_bytes()[start:end]


def select_rules(command, translation):
    commands, translations = set(), set()
    for flags in profiles:
        for module in modules:
            _, _, edges = trace(module, flags)
            chosen = []
            for kind, definition, use in edges:
                path, start, end = definition
                if kind == b"command" and path.name == "rules.ch" and path.read_bytes()[end:].startswith(b" <x>"):
                    chosen.append(command)
                    commands.update((definition, use))
                elif kind == b"translate" and path.name == "emit.ch":
                    chosen.append(translation)
                    translations.update((definition, use))
                else:
                    continue
                require(spelling(definition) == spelling(use) == chosen[-1], edges)
            require(chosen == [command, translation], edges)
    require(Counter(s[0].name for s in commands) ==
            {"rules.ch": 1, "main.prg": 1, "other.prg": 1}, commands)
    require(Counter(s[0].name for s in translations) ==
            {"emit.ch": 2, "rules.ch": 1}, translations)
    return commands, translations


commands, translations = select_rules(b"REGISTRE", b"HB_EMIT")
# Apply all edits in descending byte order, including two in the same rule.
for span in sorted(commands | translations, reverse=True):
    edit([span], b"ANOTE" if span in commands else b"LOG_ENTRY")
select_rules(b"ANOTE", b"LOG_ENTRY")
for flags in profiles:
    require(execute(flags) == baseline[flags], flags)
require(b"REGISTRE INICIO" in (project / "main.prg").read_bytes(), "wrong command edited")
require(b"#xcommand REGISTRE INICIO" in (project / "rules.ch").read_bytes(), "wrong rule edited")
print("OK #xcommand + #xtranslate: 6 edits, overloaded command preserved")
