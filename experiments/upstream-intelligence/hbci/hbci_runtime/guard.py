"""Accept one structural call with evidence for every requested endpoint."""
import json
import sys


def usable(page):
    if (page.get("state") != "current" or page.get("resolution") != "observed"
            or page.get("diagnostics_observed") != 0 or page.get("observed") != 1
            or len(page["rows"]) != 1 or page.get("next_offset") is not None):
        return False
    row = page["rows"][0]
    if row["kind"] != "call" or row["provider"]["evidence"] != "compiler-symbol-target":
        return False
    gaps = row["first_missing"]
    if any(gaps[k] is not None for k in ("arguments", "push", "formal", "destination", "returns", "consumer", "receiver")):
        return False
    args = row["arguments"]
    if not args or len(args) != len(row["inputs"]) or len(row["emissions"]) != 1:
        return False
    if not all(a["push_confirmed"] is True and a["formal"]["id"] and a["expression"]["id"]
               and a["association"] == "native-push/local-parameter" for a in args):
        return False
    if not row["returns"] or not all(r["evidence"] == "parser-return" and r["expression"]["id"]
                                    for r in row["returns"]):
        return False
    if row["result_use"] == "discard":
        return not row["consumers"]
    parent, = row["consumers"]
    if parent["role"] == "return":
        return parent["evidence"] == "parser-return"
    if parent["role"] == "assigned":
        receiver, = parent["receivers"]
        if not receiver["expression"]["id"]:
            return False
    return bool(parent["evidence"] == "frontend-child" and parent["expression"]["id"])


if __name__ == "__main__":
    try:
        page = json.load(sys.stdin)
        if usable(page):
            print(page["rows"][0]["id"])
            sys.exit(0)
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    sys.exit(1)
