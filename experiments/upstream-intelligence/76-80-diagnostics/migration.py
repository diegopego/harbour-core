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
        if old.get("identity_version") != 2:
            invalid.append("baseline.identity_version")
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
    if now.get("identity_version") != 2:
        invalid.append("current.identity_version")
    if now.get("state") != "current" or not now.get("scope"):
        invalid.append("current.unavailable")
    changes, used = [], set()
    for row in now["rows"]:
        matches = previous.get(row["key"], [])
        if invalid or not row["occurrence"] or len(matches) > 1:
            status, reason = "review", "invalid-context" if invalid else "ambiguous-owner-or-site"
        elif matches and matches[0]["occurrence"] == row["occurrence"]:
            if row.get("witness") and row["witness"] == matches[0].get("witness"):
                status, reason = "existing", "unique-native-owner-and-site"
            else:
                status, reason = "review", "owner-witness-changed"
        elif matches:
            status, reason = "review", "ambiguous-baseline"
        else:
            status, reason = "new", "no-matching-native-owner-and-site"
        changes.append(dict(site=row["site"], occurrence=row["occurrence"], status=status, reason=reason,
                            previous=[r["site"] for r in matches], alternatives=row["alternatives"]))
        used.add(row["key"])
    decisions = []
    for item in exceptions:
        if not all(isinstance(item.get(k), str) and item[k].strip()
                   for k in ("origin","reason","until","occurrence","baseline")):
            raise ValueError("incomplete exception")
        targets = [r for r in changes if r["occurrence"] == item["occurrence"] and r["status"] == "existing"]
        if not item["occurrence"].startswith("owners-v2:"):
            reason = "obsolete-identity"
        elif date.fromisoformat(item["until"]) < today:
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
