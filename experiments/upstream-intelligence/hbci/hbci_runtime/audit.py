"""Inventory one explicit call rule. No provider or execution claim."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from diagnostics import boundaries
from authority import selector, spelling
from project import digest, token


def collect(db, ns, members, args, answer):
    start = perf_counter()
    root = Path(answer["project"])
    unit = str((root / args.unit).resolve())
    name = selector(args.name)
    rule = "call.v1." + name
    selected = [m for m in members if m["unit"] == unit]
    answer = dict(answer, requested_name=args.name)
    gaps = []
    rows = []
    if answer["state"] != "current" or answer["diagnostics_observed"] or len(selected) != 1:
        return dict(answer, gaps=["profile.incomplete"], rule=rule)
    member, = selected
    g = member["generation"]
    data = json.loads(db.execute("SELECT provenance FROM generation WHERE id=?", (g,)).fetchone()[0])
    deps = dict(db.execute("SELECT file,revision FROM dependency WHERE generation=? ORDER BY file", (g,)))
    source = Path(unit).read_bytes()
    if sha256(source).hexdigest() != deps.pop(unit):
        return dict(answer, gaps=["profile.stale"], rule=rule)
    context = dict(project=str(root), profile=answer["profile"], unit=str(Path(unit).relative_to(root)),
                   rule=rule, recipe=member["profile"], dependencies=deps)
    limits = list(boundaries(data))
    gaps.extend(item[0] for item in limits)
    for key in ("incomplete_origins", "pp_calls"):
        if data.get(key) != []:
            gaps.append(key)
    if db.execute("SELECT 1 FROM position_gap WHERE generation=?", (g,)).fetchone():
        gaps.append("coverage.position")
    lines = source.split(b"\n")
    groups = defaultdict(list)
    for fact in db.execute("""SELECT i.*,s.name AS caller,s.category,s.visibility FROM invocation i
        JOIN scope s ON s.generation=i.generation AND s.identity=i.owner_id
        WHERE i.generation=? AND i.kind='call' AND i.name=? ORDER BY i.file,i.start""", (g, name)):
        a, b = fact["start"], fact["end"]
        if fact["file"] != unit or spelling(source[a:b]) != name.encode() or fact["events"] != 1:
            gaps.append("coverage.origin")
            continue
        # Physical bytes corroborate a native call, never discover one.
        anchor = dict(caller=fact["caller"], category=fact["category"], visibility=fact["visibility"],
                      kind=fact["kind"], name=name, line_hash=sha256(lines[fact["line"]-1]).hexdigest())
        key = digest([context, anchor])
        site = token(ns, g, f"call.{a}.{b}")
        groups[key].append(site)
        rows.append(dict(site=site, anchor=anchor, key=key, line=fact["line"], column=fact["column_number"],
                         start=a, end=b, owner=token(ns, g, "s"+str(fact["owner_id"]))))
    if not rows:
        gaps.append("selector.unobserved")
    for row in rows:
        candidates = groups[row["key"]]
        unique = len(candidates) == 1
        row.update(occurrence=row["key"] if unique else None, alternatives=[] if unique else candidates,
                   first_missing="provider_selection" if unique else "unique_correspondence",
                   action="Revise a chamada física." if unique else "Revise todas as alternativas.")
    return dict(answer, rule=rule, scope=context, execution=uuid4().hex, generation=g,
                revision=sha256(source).hexdigest(), gaps=sorted(set(gaps)), boundaries=limits,
                rows=rows, observed=len(rows), composition_ms=round(1000*(perf_counter()-start), 4))
