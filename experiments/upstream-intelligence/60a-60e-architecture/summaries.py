"""Finite return-dependency equations and process-persistent build snapshots."""
import argparse
from collections import defaultdict
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from facts import calls, read_facts, LOCAL, STATIC
from project import digest

RULES = 1


def local_equations(units):
    functions = {(unit, key): facts for unit, data in units.items()
                 for key, facts in data["functions"].items()}
    providers = defaultdict(set)
    for unit, data in units.items():
        for name, flags, suffix in data["symbols"].values():
            key = f"{name}:{suffix}"
            if flags & LOCAL and not flags & STATIC and (unit, key) in functions:
                providers[key].add((unit, key))
    by_function = defaultdict(dict)
    for unit, data in units.items():
        for call in calls(data):
            target = (unit, call["target"])
            candidates = providers[call["target"]]
            if not call["local"]:
                target = next(iter(candidates)) if len(candidates) == 1 else None
            by_function[unit, call["function"]][call["offset"]] = target if target in functions else None
    equations = {}
    for key, facts in functions.items():
        terms, returns, inputs = {}, set(), defaultdict(dict)
        sites = by_function[key]
        indexes = {offset: index for index, offset in enumerate(sites)}
        for kind, off, a, b in facts["events"]:
            if kind in ("R", "W"):
                if b < -1 and 1 <= -b - 1 <= facts["formals"]:
                    terms[off] = {str(-b - 1)}
                else:
                    terms[off] = terms.get(b, set())
            elif kind == "B":
                terms[off] = terms.get(a, set()) | terms.get(b, set())
            elif kind == "C":
                terms[off] = {f"call:{indexes[off]}"}
            elif kind == "A":
                inputs[off][a] = sorted(terms.get(b, ()))
            elif kind == "T":
                returns.update(terms.get(a, ()))
            elif kind == "G":
                returns.add("?")
        equations[key] = dict(arity=facts["formals"], returns=sorted(returns),
                              calls=[[sites[off], inputs[off]] for off in sites])
    return equations


def components(graph):
    """Yield SCCs in dependency-first order using two iterative DFS passes."""
    inverse = {key: set() for key in graph}
    for key, targets in graph.items():
        for target in targets:
            inverse[target].add(key)
    ordered, seen = [], set()
    for root in sorted(graph):
        stack = [(root, False)]
        while stack:
            key, expanded = stack.pop()
            if expanded:
                ordered.append(key)
            elif key not in seen:
                seen.add(key)
                stack.append((key, True))
                stack.extend((target, False) for target in sorted(graph[key], reverse=True))
    seen.clear()
    groups = []
    for root in reversed(ordered):
        group, stack = [], [root]
        while stack:
            key = stack.pop()
            if key not in seen:
                seen.add(key)
                group.append(key)
                stack.extend(sorted(inverse[key], reverse=True))
        if group:
            groups.append(sorted(group))
    return reversed(groups)


def solve(equations, old_equations=None, old_values=None):
    """Recompute changed SCCs, propagating only changes to exported dependencies."""
    old_equations = old_equations or {}
    old_values = old_values or {}
    graph = {key: {tuple(target) for target, _ in eq["calls"] if target is not None}
             for key, eq in equations.items()}
    values, invalidated, reused, steps = {}, [], [], 0

    def evaluate(key):
        equation = equations[key]
        work = list(equation["returns"])
        done, result = set(), set()
        while work:
            term = work.pop()
            if term in done:
                continue
            done.add(term)
            if not term.startswith("call:"):
                result.add(term)
                continue
            target, actuals = equation["calls"][int(term[5:])]
            if target is None:
                result.add("?")
                continue
            for formal in values[tuple(target)]:
                if formal == "?":
                    result.add("?")
                elif str(formal) in actuals:
                    work.extend(actuals[str(formal)])
                else:
                    result.add("?")
        return result

    for group in components(graph):
        changed = any(equations[key] != old_equations.get(key) or key not in old_values
                      for key in group)
        upstream = set().union(*(graph[key] for key in group)) - set(group)
        changed |= any(values[key] != old_values.get(key) for key in upstream)
        if not changed:
            values.update((key, set(old_values[key])) for key in group)
            reused.extend(group)
            continue
        invalidated.extend(group)
        values.update((key, set()) for key in group)
        # Each strict iteration adds at least one of arity + unknown bits.
        budget = 1 + sum(equations[key]["arity"] + 1 for key in group)
        for _ in range(budget):
            steps += 1
            following = {key: values[key] | evaluate(key) for key in group}
            if all(following[key] == values[key] for key in group):
                break
            values.update(following)
        else:
            raise ValueError(f"invalid domain or unconverged summary: {group}")
    return values, {"invalidated": invalidated, "reused": reused, "iterations": steps}


def materialize(work, database):
    receipt = json.loads((work / "receipt.json").read_text())
    profile = receipt["profile"]
    if not json.loads((work / "session-status.json").read_text())["complete"]:
        raise ValueError("incomplete build")
    if digest(work / "app") != receipt["product"]:
        raise ValueError("unattested product")
    db = sqlite3.connect(database)
    try:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, RULES):
            raise ValueError("incompatible summary schema")
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(f"PRAGMA user_version = {RULES}")
            db.execute("CREATE TABLE IF NOT EXISTS snapshots (id PRIMARY KEY, profile, payload)")
            db.execute("CREATE TABLE IF NOT EXISTS current (profile PRIMARY KEY, id)")
            row = db.execute("SELECT s.payload FROM snapshots s JOIN current c ON c.id=s.id "
                             "WHERE c.profile=?", (profile,)).fetchone()
            old = json.loads(row[0]) if row else {}
            old_units = old.get("units", {}) if old.get("tool") == receipt["tools"] else {}
            units, collected, reused = {}, [], []
            for name, provenance in receipt["units"].items():
                sidecar = work / (name + ".c.hbci8b")
                generation = digest(sidecar)
                if generation != provenance[".c.hbci8b"]:
                    raise ValueError("unattested sidecar")
                previous = old_units.get(name)
                if previous and generation == previous["generation"]:
                    unit = previous["facts"]
                    unit["symbols"] = {int(slot): value for slot, value in unit["symbols"].items()}
                    reused.append(name)
                else:
                    unit = read_facts(sidecar)
                    collected.append(name)
                units[name] = {"generation": generation, "source": receipt["inputs"][name + ".prg"],
                               "facts": unit}
            equations = local_equations({name: entry["facts"] for name, entry in units.items()})
            # Normalize JSON boundaries so freshly compiled and cached equations compare equally.
            equations = {key: json.loads(json.dumps(eq)) for key, eq in equations.items()}
            previous_equations = {tuple(key): eq for key, eq in old.get("equations", [])} if old_units else {}
            previous_values = {tuple(key): set(value) for key, value in old.get("values", [])} if old_units else {}
            values, stats = solve(equations, previous_equations, previous_values)
            snapshot = receipt["build"]
            payload = {"version": RULES, "profile": profile, "build": snapshot,
                       "tool": receipt["tools"], "units": units,
                       "equations": sorted(equations.items()),
                       "values": [(key, sorted(value)) for key, value in sorted(values.items())]}
            db.execute("INSERT OR IGNORE INTO snapshots VALUES (?, ?, ?)",
                       (snapshot, profile, json.dumps(payload)))
            db.execute("INSERT INTO current VALUES (?, ?) ON CONFLICT(profile) DO UPDATE SET id=excluded.id",
                       (profile, snapshot))
        return dict(stats, snapshot=snapshot, profile=profile, collected=collected, reused_units=reused)
    finally:
        db.close()


def query(database, profile, function, *, snapshot=None, work=None):
    state = "historical" if snapshot else "last_verified"
    if work is not None and snapshot is None:
        if not json.loads((work / "session-status.json").read_text())["complete"]:
            raise ValueError("incomplete build; request a historical snapshot explicitly")
        snapshot = json.loads((work / "receipt.json").read_text())["build"]
        state = "current"
    with closing(sqlite3.connect(database)) as db:
        if db.execute("PRAGMA user_version").fetchone()[0] != RULES:
            raise ValueError("incompatible summary schema")
        if snapshot is None:
            row = db.execute("SELECT s.payload FROM snapshots s JOIN current c ON c.id=s.id "
                             "WHERE c.profile=?", (profile,)).fetchone()
        else:
            row = db.execute("SELECT payload FROM snapshots WHERE profile=? AND id=?",
                             (profile, snapshot)).fetchone()
    if row is None:
        raise ValueError("snapshot unavailable")
    payload = json.loads(row[0])
    return {"snapshot": payload["build"], "profile": profile, "state": state,
            "rows": [[key, value] for key, value in payload["values"] if key[1] == function]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    actions = parser.add_subparsers(dest="action", required=True)
    publish = actions.add_parser("materialize")
    publish.add_argument("work", type=Path)
    publish.add_argument("database", type=Path)
    inspect = actions.add_parser("query")
    inspect.add_argument("database", type=Path)
    inspect.add_argument("profile")
    inspect.add_argument("function")
    inspect.add_argument("work", type=Path, nargs="?")
    inspect.add_argument("--snapshot")
    args = parser.parse_args()
    try:
        if args.action == "materialize":
            result = materialize(args.work, args.database)
        else:
            result = query(args.database, args.profile, args.function, snapshot=args.snapshot, work=args.work)
    except (OSError, ValueError, sqlite3.Error) as err:
        parser.exit(1, f"{err}\n")
    print(json.dumps(result))
