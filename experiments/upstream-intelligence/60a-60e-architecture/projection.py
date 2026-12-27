"""Common query projection for A, B and C. Positions refer to final P-code."""
import json
from pathlib import Path
import sqlite3
import sys

from facts import calls, read_facts


def native_projection(unit, function):
    return [[item["offset"], item["line"], item["target"].split(":")[0]]
            for item in calls(unit) if item["function"] == function and item["target"] != "QOUT:0"]


def reference_projection(answer):
    return sorted([[row["offset"], row["emitted_line"], row["name"]] for row in answer["rows"]
                   if row["kind"] == "call_result" and not row["context"] and
                   row.get("name") not in (None, "QOUT")])


def stored_projection(database, work, unit, function):
    status = json.loads((work / "session-status.json").read_text())
    if not status["complete"]:
        raise ValueError("incomplete current build")
    receipt = json.loads((work / "receipt.json").read_text())
    with sqlite3.connect(database) as db:
        row = db.execute("SELECT payload FROM snapshots WHERE id=?", (receipt["build"],)).fetchone()
    data = json.loads(row[0])["units"][unit]["facts"]
    data["symbols"] = {int(slot): value for slot, value in data["symbols"].items()}
    return native_projection(data, function)


if __name__ == "__main__":
    variant, work, unit, function, *rest = sys.argv[1:]
    work = Path(work)
    if variant == "B":
        result = native_projection(read_facts(work / (unit + ".c.hbci8b")), function)
    else:
        result = stored_projection(rest[0], work, unit, function)
    print(json.dumps(result))
