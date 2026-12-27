"""Compare incremental results with independent clean builds and bounded equations."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

from project import LAB, fixture, manifest, run_build
from summaries import materialize, query, solve


def equation_tests():
    def eq(terms, *sites):
        return {"arity": 2, "returns": terms, "calls": sites}

    chain = {("chain", str(i)): eq(["call:0"], (("chain", str(i + 1)), {"1": ["1"]}))
             for i in range(12)}
    chain["chain", "12"] = eq(["1"])
    chain_values, chain_stats = solve(chain)
    assert chain_values["chain", "0"] == {"1"}
    left, right, join, a, b = [("test", name) for name in ("left", "right", "join", "a", "b")]
    graph = {
        left: eq(["1"]), right: eq(["2"]),
        join: eq(["call:0", "call:1"], (left, {"1": ["1"]}), (right, {"2": ["2"]})),
        a: eq(["1", "call:0"], (b, {"1": ["1"], "2": ["2"]})),
        b: eq(["2", "call:0"], (a, {"1": ["1"], "2": ["2"]})),
    }
    values, stats = solve(graph)
    assert values[a] == values[b] == values[join] == {"1", "2"}, values
    unresolved = dict(graph)
    unresolved[join] = eq(["call:0", "call:1"], (left, {"1": ["1"]}), (None, {"2": ["2"]}))
    changed, incremental = solve(unresolved, graph, values)
    assert changed[join] == {"1", "?"} and incremental["invalidated"] == [join]
    assert solve(unresolved)[0] == changed
    return {"chain_links": 12, "chain_iterations": chain_stats["iterations"],
            "mutual_diamond_iterations": stats["iterations"], "unknown": sorted(changed[join])}


def snapshot_data(db, snapshot):
    with sqlite3.connect(db) as connection:
        row = connection.execute("SELECT payload FROM snapshots WHERE id=?", (snapshot,)).fetchone()
    payload = json.loads(row[0])
    return [payload["units"], payload["equations"], payload["values"]]


def test(area, hbmk):
    area.mkdir()
    source, work = area / "src", area / "work"
    db = area / "summaries.db"
    fixture(source)

    def build(folder, database, *, alternate=False):
        proc, session = run_build(source, hbmk, folder, alternate=alternate)
        assert proc.returncode == 0, session["trace"]
        manifest(source, folder, session)
        result = materialize(folder, database)
        return dict(result, compiled=session["compiled"])

    first = build(work, db)
    other = build(area / "profile", db, alternate=True)
    warm = build(work, db)
    assert not warm["invalidated"] and not warm["compiled"] and len(warm["reused_units"]) == 4
    assert query(db, "standard", "MYFUNC:0", work=work)["rows"] == [[["middle", "MYFUNC:0"], ["1"]]]
    leaf = source / "leaf.prg"
    header = source / "profile.ch"
    scenarios = [("body_same_summary", leaf, lambda s: s.replace("+ 1", "+ 2")),
                 ("position_only", leaf, lambda s: "// deslocamento\n" + s),
                 ("shared_ch", header, lambda s: s.replace("VALUE 1", "VALUE 3")),
                 ("summary_propagation", leaf, lambda s: s.replace("RETURN p + 2", "RETURN 7")),
                 ("interface", leaf, lambda s: s.replace("( p )", "( p, second )"))]
    edits = {}
    for name, path, edit in scenarios:
        path.write_text(edit(path.read_text()))
        current = build(work, db)
        clean_db = area / (name + ".db")
        clean = build(area / (name + "-work"), clean_db)
        assert snapshot_data(db, current["snapshot"]) == snapshot_data(clean_db, clean["snapshot"]), name
        edits[name] = current
    assert not edits["body_same_summary"]["invalidated"]
    assert not edits["position_only"]["invalidated"]
    assert ("middle", "MYFUNC:0") in edits["summary_propagation"]["invalidated"]
    assert query(db, "standard", "MYFUNC:0", work=work)["rows"] == [[["middle", "MYFUNC:0"], []]]
    assert query(db, "alternate", "MYFUNC:0")["snapshot"] == other["snapshot"]
    subprocess_answer = subprocess.check_output([sys.executable, "-B", LAB / "summaries.py", "query",
                                                 db, "standard", "MYFUNC:0", work], text=True)
    assert json.loads(subprocess_answer)["rows"] == [[["middle", "MYFUNC:0"], []]]
    leaf.write_text("FUNCTION MyFunc1(\n")
    failure, _ = run_build(source, hbmk, work)
    assert failure.returncode
    for action in (lambda: materialize(work, db), lambda: query(db, "standard", "MYFUNC:0", work=work)):
        try:
            action()
        except ValueError:
            pass
        else:
            raise AssertionError("accepted incomplete build")
    historical = query(db, "standard", "MYFUNC:0", snapshot=first["snapshot"])
    assert historical["rows"] == [[["middle", "MYFUNC:0"], ["1"]]]
    invalid = area / "invalid.db"
    with sqlite3.connect(invalid) as connection:
        connection.execute("PRAGMA user_version = 99")
    try:
        query(invalid, "standard", "MYFUNC:0")
    except ValueError:
        incompatible = True
    else:
        raise AssertionError("accepted incompatible cache")
    return {"first": first, "warm": warm, "edits": edits, "equations": equation_tests(),
            "restarted": True, "partial_refused": True, "historical": historical,
            "incompatible_refused": incompatible}


if __name__ == "__main__":
    print(json.dumps(test(*(Path(arg).resolve() for arg in sys.argv[1:])), indent=2))
