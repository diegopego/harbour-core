"""Read-only preview for explicit method owners in a single Harbour build profile."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import tempfile

from messages import Messages, build, origin


def implementation_origin(index, item, token):
    parts = token.get("fragments", [])
    if ([p["text"].upper() for p in parts] != [item["owner"], "_", item["selector"]]
            or not item["source"] or parts[-1].get("source") != item["source"]):
        return None
    links = index.literal_links[item["module"]][origin(item["source"])]
    if len(links) == 1:
        file, start, end = next(iter(links))
        return dict(file=file, start=start, end=end)


def plan(index, project, owners, old, new):
    project = project.resolve()
    owners = {name.upper() for name in owners}
    if not all(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", s) for s in (old, new)):
        raise ValueError("expected simple ASCII selectors")
    old = old.upper()
    if old == new.upper() or not owners:
        raise ValueError("specify a new selector and at least one owner")
    for cls in sorted(owners):
        if (cls, old) not in index.members:
            raise ValueError(f"no indexed definition for {cls}:{old}")

    # Preserve competing bases. These are possibilities, not VM lookup precedence.
    def remaining(cls):
        if cls not in owners and (cls, old) in index.members:
            return {cls}
        return {target for base in index.parents[cls] for target in remaining(base)}

    impacts, conflicts, review, edits = [], list(index.issues), [], []
    bodies = []
    groups = defaultdict(list)
    cache = {}
    for cls in sorted(index.parents):
        before = set(index.candidates(cls, old, True))
        if before & owners:
            impacts.append(dict(receiver=cls, before=sorted(before),
                                oldAfter=sorted(remaining(cls))))
        if index.ancestors(cls) & owners:
            occupied = index.candidates(cls, new.upper(), True)
            if occupied:
                conflicts.append(dict(reason="destination-in-use", receiver=cls, owners=occupied))
            if (cls, "_" + old) in index.members:
                conflicts.append(dict(reason="paired-writer", receiver=cls))

    def record(role, item, targets):
        entry = dict(role=role, candidates=sorted(targets))
        for key in ("receiver", "declared", "module", "routine", "via", "owner", "selector", "access"):
            if key in item:
                entry[key] = item[key]
        src = item["source"]
        if not targets and item["selector"] in (old, None):
            review.append(dict(reason="dynamic" if not item["selector"] else "unresolved",
                               source=src, **entry))
        if src:
            groups[origin(src)].append(entry)
        elif owners.intersection(targets):
            conflicts.append(dict(reason="missing-origin", **entry))

    routines = {(module, fn["name"]["value"]): fn["name"] for module, fn in index.routines}
    for item in index.members.values():
        if item["registration"] == "ADDMETHOD":
            body = item["implementation"]
            token = routines.get((item["module"], body), {})
            src = implementation_origin(index, item, token)
            if item["owner"] in owners and item["selector"] == old:
                bodies.append(dict(symbol=body, fragments=token.get("fragments", []), matched=src))
                if not src:
                    review.append(dict(reason="separate-implementation", owner=item["owner"],
                                       module=item["module"], symbol=body, source=token.get("source")))
            if src:
                record("implementation", dict(item, source=src),
                       [item["owner"]] if item["selector"] == old else [])
        record("definition", item, [item["owner"]] if item["selector"] == old else [])
    for item in index.signatures:
        record("signature", item, index.candidates(item["owner"], old, True)
               if item["selector"] == old else [])
    for item in index.sends:
        record("send", item, item["candidates"] if item["selector"] == old else [])

    for (file, start, end), uses in sorted(groups.items()):
        candidates = {cls for use in uses for cls in use["candidates"]}
        if not candidates & owners:
            continue
        site = dict(file=file, start=start, end=end, uses=uses)
        path = (project / file).resolve()
        if not path.is_relative_to(project) or not path.is_file():
            conflicts.append(dict(reason="external-origin", **site))
            continue
        if file not in cache:
            data = path.read_bytes()
            cache[file] = data, hashlib.sha256(data).hexdigest()
        data, digest = cache[file]
        site.update(line=data.count(b"\n", 0, start) + 1, sha256=digest)
        if not 0 <= start < end <= len(data) or data[start:end].upper() != old.encode():
            conflicts.append(dict(reason="indirect-or-stale-origin", **site))
        elif candidates - owners or any(not u["candidates"] for u in uses):
            conflicts.append(dict(reason="shared-origin" if len(uses) > 1 else "mixed-targets",
                                  outside=sorted(candidates - owners), **site))
        else:
            edits.append(dict(before=data[start:end].decode(), after=new, **site))
    return dict(previewOnly=True, incomplete=True, owners=sorted(owners), old=old, new=new,
                bodies=bodies, impacts=impacts, conflicts=conflicts, review=review, proposals=edits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("modules", nargs="+")
    parser.add_argument("--owner", action="append", required=True)
    parser.add_argument("--rename", nargs=2, required=True, metavar=("OLD", "NEW"))
    parser.add_argument("-I", type=Path, action="append", default=[])
    parser.add_argument("-D", action="append", default=[])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        build(work)
        idx = Messages(work, args.project.resolve(), args.modules,
                       [p.resolve() for p in args.I], args.D)
        print(json.dumps(plan(idx, args.project, args.owner, *args.rename), indent=2))
