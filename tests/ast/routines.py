"""Direct routine lookup shared by the project index and the hash call tracer."""
from collections import defaultdict


class Routines:
    def __init__(self, trees):
        self.public = defaultdict(list)
        self.static = defaultdict(list)
        for module, tree in trees.items():
            for fn in tree["children"]:
                if fn["kind"] != "Routine":
                    continue
                name = fn["name"]["value"].upper()
                if fn["scopeFlags"] == 1:
                    self.public[name].append((module, fn))
                elif fn["scopeFlags"] == 2:
                    self.static[module, name].append((module, fn))

    def lookup(self, caller, name):
        name = name.upper()
        return self.static.get((caller, name)) or self.public.get(name, [])
