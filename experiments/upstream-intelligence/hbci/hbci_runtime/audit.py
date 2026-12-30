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
    started = perf_counter()
    root = Path(answer["project"])
    unit = str((root / args.unit).resolve())
    name = selector(args.name)
    rule = "call.v1." + name
    selected = [m for m in members if m["unit"] == unit]
    answer = dict(answer, requested_name=args.name, identity_version=2)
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
    # Follow native parent handles only within this generation. An anonymous
    # sibling has no persistent discriminator, even at a distinct offset.
    scopes = {r["identity"]: r for r in db.execute("SELECT * FROM scope WHERE generation=?", (g,))}
    siblings = defaultdict(list)
    for scope in scopes.values():
        siblings[scope["parent"], scope["category"], scope["name"]].append(scope)

    def lineage(owner):
        chain, seen, unique = [], set(), True
        while owner is not None:
            if owner in seen or owner not in scopes:
                return chain, None
            seen.add(owner)
            r = scopes[owner]
            chain.append({k: r[k] for k in ("category", "name", "visibility", "static")})
            if (len(siblings[r["parent"], r["category"], r["name"]]) != 1
                    or r["file"] != unit or r["start"] is None):
                unique = False
            owner = r["parent"]
        return chain, r["start"] if unique and chain and r["name"] else None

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
        chain, start = lineage(fact["owner_id"])
        anchor["owners"] = chain
        key = "owners-v2:" + digest([context, anchor])
        # Corroborate the native path with the bytes from its outer
        # declaration. A changed prefix needs human correspondence.
        witness = sha256(source[start:] if len(chain) > 1 else source[start:b]).hexdigest() if start is not None and start < a else None
        site = token(ns, g, f"call.{a}.{b}")
        groups[key].append(site)
        rows.append(dict(site=site, witness=witness, anchor=anchor, key=key, line=fact["line"], column=fact["column_number"],
                         start=a, end=b, owner=token(ns, g, "s"+str(fact["owner_id"]))))
    if not rows:
        gaps.append("selector.unobserved")
    for row in rows:
        candidates = groups[row["key"]]
        unique = len(candidates) == 1 and bool(row["witness"])
        row.update(occurrence=row["key"] if unique else None, alternatives=[] if unique else candidates,
                   first_missing="provider_selection" if unique else "unique_correspondence",
                   action="Revise a chamada física." if unique else "Revise todas as alternativas.")
    return dict(answer, rule=rule, scope=context, execution=uuid4().hex, generation=g,
                revision=sha256(source).hexdigest(), gaps=sorted(set(gaps)), boundaries=limits,
                rows=rows, observed=len(rows), composition_ms=round(1000*(perf_counter()-started), 4))
