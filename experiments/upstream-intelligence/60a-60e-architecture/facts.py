"""Read the finite ABI 1 local observations without compiler structures."""
from pathlib import Path

STATIC = 0x0002
LOCAL = 0x0200


def read_facts(path):
    lines = Path(path).read_text().splitlines()
    if len(lines) < 2 or lines[0] != "HBCI8B\t1" or not lines[-1].startswith("END\t"):
        raise ValueError(f"incomplete or incompatible observation: {path}")
    symbols, functions = {}, {}
    for line in lines[1:-1]:
        kind, offset, a, b, name = line.split("\t")
        offset, a, b = map(int, (offset, a, b))
        if kind == "S":
            symbols[offset] = (name, a, b)
        elif kind == "F":
            key = f"{name}:{b}"
            if key in functions:
                raise ValueError(f"ambiguous function identity: {key}")
            events = []
            functions[key] = {"formals": a, "events": events}
        else:
            events.append([kind, offset, a, b])
    stats = dict(zip(("before", "final", "instructions"), map(int, lines[-1].split("\t")[1:]),
                     strict=True))
    if stats["final"] != len(functions):
        raise ValueError("function count mismatch")
    return {"symbols": symbols, "functions": functions, "stats": stats}


def calls(unit):
    for function, facts in unit["functions"].items():
        for kind, offset, slot, line in facts["events"]:
            if kind == "C":
                name, flags, suffix = unit["symbols"][slot]
                yield dict(function=function, offset=offset, slot=slot, line=line,
                           target=f"{name}:{suffix}", static=bool(flags & STATIC),
                           local=bool(flags & LOCAL))


def reaching(unit, function):
    events = unit["functions"][function]["events"]
    return [(offset, slot, origin) for kind, offset, slot, origin in events if kind == "R"]
