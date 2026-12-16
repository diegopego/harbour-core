"""Count syntax only. A matching spelling does not prove a receiver's type."""
from collections import Counter
from pathlib import Path
import tempfile

from analyze import ROOT, compile_probe, resolve


def nodes(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from nodes(child)
    elif isinstance(value, list):
        for item in value:
            yield from nodes(item)


def inventory(work):
    project = ROOT / "contrib/hbhttpd"
    stats = Counter()
    keys = Counter()
    for module in ("core.prg", "widgets.prg", "log.prg"):
        tree = {}
        resolve(work, project, module, (), ROOT / "include", ROOT / "bin/linux/gcc/harbour",
                extra=[ROOT / "contrib/hbssl"], tree=tree)
        for node in nodes(tree):
            if node.get("kind") != "VariableAt":
                continue
            base, indexes = node["children"]
            if base["kind"] == "Variable" and base["name"].get("value") == "HCONFIG":
                form = "hConfig"
            elif base["kind"] == "Message" and base["selector"].get("value") == "HCONFIG":
                form = "message:hConfig"
            else:
                continue
            first = indexes["children"][0]
            literal = first["kind"] == "String"
            stats[module, form, "literal" if literal else "expression"] += 1
            if literal:
                keys[first["value"]] += 1
    return stats, keys


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        compile_probe(work)
        stats, keys = inventory(work)
        print(stats, keys)
