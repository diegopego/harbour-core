"""Physical origins for the experimental registro.ch and match.ch rules."""
from collections import defaultdict
import os
from pathlib import Path


def collect(trace, root, locate):
    declarations, edges = [], []
    files, storage = {}, []

    def span(key):
        site = locate(key, None)
        if site:
            path, start, end = site
            return os.path.relpath(path, root), start, end

    def spelling(site):
        name, start, end = site
        if name not in files:
            files[name] = (root / name).read_bytes()
        return files[name][start:end].decode("ascii", errors="replace").upper()

    for row in trace.splitlines():
        if row.startswith(b"adt-decl\t"):
            _, pattern, kind, *keys = row.split(b"\t")
            rule = span(pattern)
            if rule and Path(rule[0]).name.lower() == "storage.ch" and kind.upper() == b"STORAGE":
                parts = list(map(span, keys))
                if not all(parts) or spelling(parts[-2]) != "AS":
                    raise ValueError("invalid STORAGE origin")
                storage.append(parts)
                continue
            if not rule or Path(rule[0]).name.lower() not in ("registro.ch", "match.ch"):
                continue
            sites = list(map(span, keys))
            if len(sites) < 2 or not all(sites):
                continue
            owner, second, *fields = sites
            label = spelling(owner)
            if kind.upper() == b"RECORD":
                declarations.append(("record", owner[0], label, owner))
                fields.insert(0, second)
            else:
                declarations.append(("union", owner[0], label, owner))
                declarations.append(("variant", label, spelling(second), second))
                label += "." + spelling(second)
            for field in fields:
                declarations.append(("field", label, spelling(field), field))
        elif row.startswith(b"match-literal\t"):
            _, pattern, _, literal, use = row.split(b"\t")
            if pattern == literal:
                continue
            source = span(pattern)
            if not source or Path(source[0]).name.lower() not in ("registro.ch", "match.ch", "composto.ch"):
                continue
            if spelling(source) in ("PM_ARM", "NOVO", "PM_KNOWN", "PM_VARIANTS", "PM_UNARY",
                                    "PM_RECORD", "CAMPO"):
                a, b = span(literal), span(use)
                if a and b:
                    edges.append((a, b))
    by_path = {}
    for kind, owner, name, site in declarations:
        key = (name,) if kind in ("record", "union") else (*owner.split("."), name)
        by_path[key] = site
    ids = {}
    for parts in storage:
        path = ()
        for part in parts[:-2]:
            path += (spelling(part),)
            if path not in by_path:
                raise ValueError(("unknown STORAGE path", path))
            edges.append((by_path[path], part))
        file, start, end = parts[-1]
        ids[path] = (root / file).read_bytes()[start:end].decode("ascii")
    effective = set()
    for path, site in by_path.items():
        key = (*path[:-1], ids.get(path, path[-1]).upper())
        if key in effective:
            raise ValueError(("storage collision", key))
        effective.add(key)
    return declarations, edges, [(site, ids.get(path)) for path, site in by_path.items()]


class DataSymbols:
    def __init__(self, units):
        self.keys = defaultdict(set)
        self.uses = defaultdict(set)
        self.owners = defaultdict(set)
        self.storage = {}
        for declarations, edges, identities in units.values():
            for site, value in identities:
                if self.storage.setdefault(tuple(site), value) != value:
                    raise ValueError(("inconsistent storage identity", site))
            for kind, owner, name, site in declarations:
                key = kind, owner, name
                self.keys[key].add(tuple(site))
                self.owners[tuple(site)].add(tuple(site))
            for source, use in edges:
                self.uses[tuple(source)].add(tuple(use))
                self.owners[tuple(use)].add(tuple(source))

    def sites(self, kind, owner, old, new):
        if kind in ("variant", "field"):
            owner = owner.upper()
        definitions = self.keys.get((kind, owner, old.upper()), set())
        if len(definitions) != 1:
            raise ValueError("unknown or ambiguous data declaration")
        for other, scope, name in self.keys:
            if name == new.upper() and ((kind == other and scope == owner) or
                    (kind in ("record", "union") and other in ("record", "union"))):
                raise ValueError("occupied data destination")
        definition, = definitions
        sites = {definition} | self.uses[definition]
        if any(self.owners[loc] != {definition} for loc in sites):
            raise ValueError("shared data origin")
        if self.storage.get(definition):
            return sites, []
        reason = "hash-key-changes" if kind == "field" else "runtime-tag-changes"
        return sites, [dict(reason=reason, owner=owner, before=old, after=new)]
