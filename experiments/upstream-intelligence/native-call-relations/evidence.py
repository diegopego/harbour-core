"""Keep compact proof and distinguish expected historical failures."""
from pathlib import Path
import json
import sys

t, out = map(Path, sys.argv[1:])
out.mkdir(exist_ok=True)
lab = Path(__file__).resolve().parent


def read(name):
    return json.loads((t/(name+".json")).read_text())


def save(name, value):
    (out/(name+".json")).write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n")


for name in ("blind", "multi", "removal", "baseline"):
    save(name, read(name))
for name in ("audit.jsonl", "cost.json"):
    (out/name).write_bytes((t/name).read_bytes())
audit = [json.loads(line) for line in (out/"audit.jsonl").read_text().splitlines()]
assert len(audit) == 41 and sum(len(row["edits"]) for row in audit) == 210
for row, old in zip(audit, (lab.parent/"native-expressions/results/audit.jsonl").read_text().splitlines(), strict=True):
    previous = json.loads(old)
    del row["streams"], previous["streams"]
    assert row == previous
before, after = read("before"), read("after")
targets = {}
for unit in before:
    assert before[unit]["sha256"] == after[unit]["sha256"]
    rows = []
    for a,b in zip(before[unit]["rows"], after[unit]["rows"], strict=True):
        assert a["site"] == b["site"] and a["edits"] == b["edits"]
        rows.append([*a["site"], b["edits"]])
    targets[unit] = dict(sha256=before[unit]["sha256"], targets=rows)
save("targets", targets)
save("reserve", {f"{v}-{line}":read(f"timing/{v}-{line}") for v in ("base","current") for line in (51,56)})
assert "test_operational.py\", line 193" in (t/"regression.log").read_text()
assert "runtime_link.py\", line 139" in (t/"runtime_link.log").read_text()
assert "AssertionError: ('real-gc0'" in (t/"parity.log").read_text()
historical = [line for line in (t/"all.log").read_text().splitlines() if not line.endswith(" [] []")]
assert len(historical) == 2
b,c = read("checked"),read("legacy/277688668631568")
def refused(d):
    return [k for k,v in d.items() if isinstance(v,dict) and v.get("decision") == "refused"]


assert len(refused(b)) == 21 and len(refused(c)) == 14
scale = read("later-reg")["scale"]
batch = read("pp-review")["results"]["batch"]
all_cases = read("all")["recipes"]
assert len(all_cases) == 18
assert read("fresh")["negative"]["decision"] == "refused"
assert read("rollback")["restored"]
assert read("distribution")["repeatable_manifest"]
assert len(read("later-link")) == 5
assert len((t/"freeze.log").read_text().splitlines()) == 7
assert len(read("authority")["rejected"]) == 6
save("checks", dict(n1=read("accept"), control=read("control"), rollback=read("rollback"),
                    authority=read("authority"), historical_freeze=(t/"freeze.log").read_text().splitlines(),
                    n2b=refused(b), n2c=refused(c), n3=read("fresh")["negative"]["reason"],
                    historical=["test_operational.py:193", "runtime_link.py:139", *historical],
                    parity={k:v["status"] for k,v in all_cases.items()},
                    scale={k:scale[k]["accepted"] for k in ("m19","rtl","core")},
                    vm=read("later-link"), adoption=read("adoption")["mismatches"],
                    batch=batch["counts"], projects=batch["projects"],
                    repeatable=read("distribution")["repeatable_manifest"]))
