"""Compare an explicitly selected, trusted baseline with a fresh audit."""
from collections import defaultdict
from datetime import date
from hashlib import sha256
import json


def pin(page):
    return sha256(json.dumps(page, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def compare(now, baseline=None, exceptions=(), today=None):
    today = today or date.today()
    previous = defaultdict(list)
    invalid = []
    if baseline is not None:
        old = baseline["audit"]
        if pin(old) != baseline["digest"]:
            invalid.append("baseline.digest")
        if old.get("schema") != "hbci.audit" or old.get("version") != 1 or old.get("state") != "current":
            invalid.append("baseline.version_or_state")
        if not old.get("scope") or old.get("observed") != len(old["rows"]):
            invalid.append("baseline.incomplete")
        for key in ("profile","unit","project","rule","recipe","dependencies"):
            if old.get("scope", {}).get(key) != now.get("scope", {}).get(key):
                invalid.append("baseline." + key)
        if not invalid:
            for row in old["rows"]:
                previous[row["key"]].append(row)
    if now.get("state") != "current" or "scope" not in now:
        invalid.append("current.unavailable")
    changes, used = [], set()
    for row in now["rows"]:
        matches = previous.get(row["key"], [])
        if invalid or not row["occurrence"] or len(matches) > 1:
            status = "review"
        elif matches and matches[0]["occurrence"] == row["occurrence"]:
            status = "existing"
        else:
            status = "new"
        changes.append(dict(site=row["site"], occurrence=row["occurrence"], status=status,
                            previous=[r["site"] for r in matches], alternatives=row["alternatives"]))
        used.add(row["key"])
    decisions = []
    for item in exceptions:
        if not all(isinstance(item.get(k), str) and item[k].strip()
                   for k in ("origin","reason","until","occurrence","baseline")):
            raise ValueError("incomplete exception")
        targets = [r for r in changes if r["occurrence"] == item["occurrence"] and r["status"] == "existing"]
        if date.fromisoformat(item["until"]) < today:
            reason = "expired"
        elif invalid or not baseline or item["baseline"] != baseline["digest"] or len(targets) != 1:
            reason = "unmatched"
        else:
            targets[0]["status"] = "excepted"
            reason = "applied"
        decisions.append(dict(item, decision=reason))
    absent = [r["site"] for k, rows in previous.items() if k not in used for r in rows]
    uncertain = invalid or now.get("gaps")
    return dict(invalid=invalid, changes=changes, exceptions=decisions,
                removed=[] if uncertain else absent, unconfirmed=absent if uncertain else [])
