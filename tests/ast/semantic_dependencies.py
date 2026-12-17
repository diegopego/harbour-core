"""Per-module summaries for the single-profile SQLite experiment."""
from collections import defaultdict

from argument_contracts import parameters
from nominal_contracts import annotation
from project_symbols import Project


def interface(tree, classes):
    """Exclude implementation details and source offsets except nominal type identities."""
    exports = defaultdict(list)
    for fn in tree["children"]:
        if fn["kind"] == "Routine" and fn["scopeFlags"] == 1:
            args = []
            for token, kind in parameters(fn, annotation):
                args.append(list(kind) if isinstance(kind, tuple) else kind)
            exports[fn["name"]["value"].upper()].append(args)
        elif fn["kind"] == "Declaration":
            parts = fn["children"]
            if (len(parts) >= 3 and parts[0]["kind"] == "DECLARE"
                    and parts[-1]["kind"] == "AsType"):
                exports[parts[1]["value"].upper()].append(fn)
    members = defaultdict(list)
    for m in classes["members"]:
        members[m["selector"]].append([m["owner"], m["registration"], m["implementation"]])
    return dict(exports=dict(exports), members=dict(members), parents=classes["parents"])


def consumers(old, changed):
    names, selectors = set(), set()
    for module, new in changed.items():
        previous = old[module]["interface"]
        # A new base may affect qualified, SUPER and inherited sends anywhere.
        if previous["parents"] != new["parents"]:
            return set(old)
        for field, dest in (("exports", names), ("members", selectors)):
            a, b = previous[field], new[field]
            dest.update(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    return {module for module, info in old.items()
            if names.intersection(info["names"]) or
            any(send["selector"] in selectors for send in info["sends"])}


def summarize(module, units, messages, contracts):
    tree, types, _ = units.units["nominal", (), module]
    shell = []
    for fn in tree["children"]:
        if fn["kind"] == "Routine":
            shell.append({k: fn[k] for k in ("kind", "name", "scopeFlags", "parameters")})
        elif fn["kind"] == "Declaration":
            shell.append(fn)
    classes = messages.registrations[module]
    names, targets, part = units.links[(), module]
    return dict(shell={"children": shell}, types=types, classes=classes,
                interface=interface(tree, classes), names=names, targets=targets,
                refs=list(part.refs.items()), owners=[(loc, list(keys)) for loc, keys in part.owners.items()],
                missing=sorted(part.missing), identifiers=sorted(part.names),
                sends=[s for s in messages.sends if s["module"] == module],
                references=[r for r in contracts["references"] if r["module"] == module],
                issues=[i for i in contracts["issues"] if i["module"] == module and "routine" in i])


def install(module, info, units, work, root):
    # Project._report consumes binding facts, never source edits or HRBs.
    part = Project(work, root, (), ())
    for key, refs in info["refs"]:
        part.refs[tuple(key)] = refs
    for loc, owners in info["owners"]:
        part.owners[tuple(loc)] = {tuple(k) if k else None for k in owners}
    part.names.update(info["identifiers"])
    part.missing.update(info["missing"])
    key = (), module
    units.links[key] = info["names"], [tuple(t) for t in info["targets"]], part
    units.units[key] = info["shell"], [], None, set(), [], []
    units.units["nominal", (), module] = info["shell"], info["types"], set()
