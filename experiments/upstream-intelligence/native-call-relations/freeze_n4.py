"""Supplement the immutable historical lock with the current package and consumers."""
import copy
import hashlib
import json
from pathlib import Path
import sys

lab = Path(__file__).resolve().parent
audit = lab.parent/"80a-80e-authority"
sys.path.insert(0, str(audit))
import inventory

# No new reliance on retired rules. The list describes direct fact consumers.
review = {
    "O01": ["observer.c", "compiler.patch", "transport.decode", "live.import_run",
            "expression_origin.query", "call_relations.describe"],
    "I01": ["cli", "queries.query", "call-client.prg"],
    "V01": ["call_relations.describe"],
    "N02": ["project.relation_rows (candidates only)", "call_relations.describe"],
}
actual = inventory.snapshot()
files = {k:v for k,v in actual["files"].items() if k.startswith(("hbci/hbci_runtime/", "hbci/install.py",
                                                                "80a-80e-authority/rules.json"))}
assert not any(path.endswith(("/value_flow.py", "/effects.py", "/rename.py")) for path in files)
assert actual["consumers"] == json.loads(inventory.LOCK.read_text())["consumers"]
assert not set(review) - set(actual["consumers"])
scope = dict(files=files, consumers=review, expiry={})
lock = lab/"freeze.json"
if sys.argv[1:] == ["record"]:
    lock.write_text(json.dumps(scope, sort_keys=True, indent=2)+"\n")
expected = json.loads(lock.read_text())
inventory.verify(expected, scope, "N4")
for key in ("O01", "I01", "V01", "N02", "S01", "C01"):
    trial = copy.deepcopy(scope)
    trial["consumers"].setdefault(key, []).append("extra")
    try:
        inventory.verify(expected, trial, "N4")
    except ValueError:
        print("rejected", key)
    else:
        raise AssertionError(key)
for file in ("call_relations.py", "call-client.prg", "compiler.patch", "observer.c", "transport.py", "live.py"):
    trial = copy.deepcopy(scope)
    trial["files"]["hbci/hbci_runtime/"+file] = hashlib.sha256(b"tamper").hexdigest()
    try:
        inventory.verify(expected, trial, "N4")
    except ValueError:
        print("rejected", file)
    else:
        raise AssertionError(file)
