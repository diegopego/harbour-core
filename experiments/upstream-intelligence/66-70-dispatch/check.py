"""Independent numeric oracles for the reviewed fixture."""
from probe import build, overlay, run, lab
from dispatch import paths
from pathlib import Path
import json
import sys


def check(trace, delta=10, external=106):
    events = trace["events"]
    rows = paths(events)
    assert len(rows) == 14, len(rows)
    assert len({r["site"]["offset"] for r in rows[:2]}) == 2 and rows[0]["line"] == rows[1]["line"]
    assert rows[2]["site"] == rows[3]["site"] and rows[2]["sequence"] != rows[3]["sequence"]
    assert rows[0]["frame"] == "MIDDLE:RESULT" and rows[0]["body"] == "Parent"
    assert rows[4]["selected"] == "CHILD_RESULT" and rows[5]["parent"] == rows[4]["sequence"]
    assert rows[5]["receiver"] == rows[4]["receiver"] and rows[5]["lookup_class"] == "PARENT"
    assert rows[5]["receiver_class"] == "CHILD" and rows[5]["provider"] == "PARENT"
    assert rows[9]["selected"] == "EXTERNALRESULT" and rows[9]["returned"] == external
    assert rows[9]["build_selection"]["artifact"] == trace["artifact"]
    assert all(row["provider"] != "SIDE" for row in rows)
    assert ["unknown", "MissingSelector"] in events
    assert [e[1] for e in events if e[0] in ("sum", "nested", "literal", "computed")] == [
        2 * delta + 3, delta + 23, delta + 4, delta + 25]
    via = [r for r in rows if r.get("consumer") == "via"]
    assert [r["capture"]["count"] for r in via] == [1, 2, 1]
    assert [r["caller_write"]["value"] for r in via] == [delta + 1, delta + 2, delta + 21]
    assert via[0]["capture"]["storage"] and via[0]["receiver"] == via[1]["receiver"] != via[2]["receiver"]
    return rows


if __name__ == "__main__":
    area = Path(sys.argv[1])
    proof = overlay(area)
    import subprocess
    from probe import root
    mt = subprocess.run(["gcc", "-DHB_MT_VM", "-I", root / "include", "-I", root / "src/vm",
                         "-fsyntax-only", "hvmall.c"], cwd=area, capture_output=True)
    assert mt.returncode and b"concurrent tracing unsupported" in mt.stderr
    trace = run(build(area, lab / "fixtures"))
    check(trace)
    from copy import deepcopy
    for kind, field in (("eval", 1), ("body", 2), ("select", 7), ("capture", 2)):
        broken = deepcopy(trace["events"])
        next(e for e in broken if e[0] == kind)[field] = 0 if field != 2 or kind != "body" else "Side"
        try:
            paths(broken)
        except (ValueError, KeyError):
            continue
        raise AssertionError(kind)
    print(json.dumps(dict(proof=proof, **trace)))
