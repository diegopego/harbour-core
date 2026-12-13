"""Integration oracle for the bundled two-module fixture. Never edits the checkout."""
from pathlib import Path
from collections import Counter
import shutil
import subprocess
import sys
from bindings import associations, resolve

work, tools = map(Path, sys.argv[1:])
sources = Path(__file__).with_name("complex")
project = work / "project"
include = sources.parents[2] / "include"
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


def bindings(module, flags, verify=False):
    return resolve(work, project, module, flags, include,
                   tools / "harbour" if verify else None)


def local_origins(module, flags, tokens, owner, name):
    events = bindings(module, flags, True)
    target = [e for e in events if e.owner == owner and e.name == name and e.symbol]
    symbols = {e.symbol for e in target}
    require(len(symbols) == 1, symbols)
    spans = {s for word, s in tokens if word.upper() == name}
    mapping = associations(spans, lambda: bindings(module, flags))
    selected = {s for s, refs in mapping.items() if any(e.symbol in symbols for e in refs)}
    require(Counter(e for s in selected for e in mapping[s]) == Counter(target),
            ("incomplete or mixed binding", module, flags))
    return selected


restore()
calls, hidden, local = set(), set(), set()
baseline = {}
for flags in profiles:
    first, transformed, _ = trace(modules[0], flags)
    second, _, _ = trace(modules[1], flags)
    refs = [s for name, s in first + second if name == b"emitvalue"]
    require(len(refs) == 3, refs)
    calls.update(refs)
    selected = local_origins(modules[0], flags, first, b"RUNFIRST", b"CNOME")
    consumers = local_origins(modules[1], flags, second, b"OTHER", b"CNOME")
    implicit = selected & consumers
    local.update(selected - implicit)
    require(all(s[0].suffix == ".ch" for s in implicit), implicit)
    hidden.update(implicit)
    audit, capture = "AUDIT" in flags, "IMPLICIT_READ" in flags
    require(bool(transformed.intersection(selected)) == audit, flags)
    require(bool(implicit) == capture, flags)
    baseline[flags] = execute(flags)
    expected = [b"first first " + (b"cNoMe" if audit else b"fixed") + b" cNome",
                b"first" if capture else b"fixed", b"dynamic dynamic",
                b"second second " + (b"cNome" if audit or "OTHER_AUDIT" in flags
                                     else b"fixed") + b" other",
                b"second" if capture else b"fixed"]
    require(baseline[flags] == expected, (flags, baseline[flags]))
    reasons = []
    if transformed.intersection(selected):
        reasons.append("stringified")
    if implicit:
        reasons.append("shared capture")
    print(flags, "BLOCK " + ", ".join(reasons) if reasons else "no observed conflict")

require(len(local) == 2 and len(hidden) == 1, (local, hidden))
require(Counter(s[0].name for s in calls) == {"main.prg": 1, "emit.ch": 2}, calls)
# Force rejected edits in a disposable copy to prove each hazard at runtime.
edit(local, b"cCliente")
for flags in profiles:
    current = bindings(modules[0], flags, True)
    lost = [e for e in current if e.owner == b"RUNFIRST" and e.name == b"CNOME"]
    require(len(lost) == int("IMPLICIT_READ" in flags) and
            all(e.scope == 0 and e.symbol is None for e in lost), lost)
    expected = list(baseline[flags])
    if "AUDIT" in flags:
        expected[0] = b"first first cCliente cNome"
    if "IMPLICIT_READ" in flags:
        expected[1] = b"dynamic"
    require(execute(flags) == expected, flags)
edit(hidden, b"cCliente")
# A naive header repair breaks Other(). The fixture has a dynamic fallback
# so the error can be checked without triggering an interactive error dialog.
other = bindings(modules[1], ("IMPLICIT_READ",), True)
require(any(e.owner == b"OTHER" and e.name == b"CCLIENTE" and e.scope == 0
            for e in other), other)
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
