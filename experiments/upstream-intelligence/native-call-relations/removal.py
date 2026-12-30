"""Disposable compiler only. Suppression precedes both counting and writing."""
import json
from pathlib import Path
import subprocess
import sys
import uuid

lab = Path(__file__).resolve().parent
core = lab.parents[2]
t = Path(sys.argv[1])
sys.path.insert(0, str(lab.parent / "hbci/tests"))
from replay_install import materialize

product = "9c5e849a92e4bfc67f8f7aed21ec5340c7396a28"
source = t / "minus-source"
materialize(product, source)
observer = source / "hbci_runtime/observer.c"
body = observer.read_text()
for name, anchor in (("formal", "void hbci_formal("), ("return", "void hbci_return("),
                     ("argument", "static void hbci_edge("), ("assigned", "static void hbci_edge(")):
    pos = body.index("{", body.index(anchor)) + 1
    guard = f' && ! strcmp( role, "{name}" )' if name in ("argument", "assigned") else ""
    body = body[:pos] + f'\n   if( getenv( "DROP" ) && ! strcmp( getenv( "DROP" ), "{name}" ){guard} ) return;' + body[pos:]
observer.write_text(body)
subprocess.run([sys.executable, "-B", source / "install.py", "install", "--prefix", t / "minus",
                "--compiler-source", core], check=True, capture_output=True)
release = (t / "current/lib/hbci/current").resolve()
sys.path.insert(0, str(release))
from live import recipe, invoke, relation_digest
from transport import decode, checksum, Rejected
from call_relations import describe

unit = lab / "fixtures/main.prg"
cfg = recipe(t, unit, [], [], 0, installation=release, cwd=core)
report = {}
for label in ("control", "argument", "formal", "return", "assigned"):
    session = uuid.uuid4().hex
    events = t / (label + "-minus.tsv")
    binary = t / "minus/lib/hbci/current/build/observed/harbour"
    result, products, _, _ = invoke(dict(cfg, environment=dict(cfg["environment"], DROP=label)),
                                    binary, t / ("out-" + label), session, events)
    assert result.returncode == 0
    if label == "control":
        reference = products
    assert products == reference
    data = decode(events.read_bytes(), session, cfg, 0)["evidence"]
    data = json.loads(json.dumps(data))
    data.update(collection=dict(run=session), expression_digest="test")
    data["relation_digest"] = relation_digest(data, 1, "test", str(unit))
    item = dict(generation=1, recipe="test", unit=str(unit))
    rows = [describe(None, "control", 1, dict(row, **item), data, int(k))
            for k, row in data["expression_origins"].items()
            if row["site"] and row["site"]["name"] in ("MYFUNC", "MYFUNC1")]
    assert len(rows) == 2
    for row in rows:
        assert row["provider"] and row["emissions"]
        assert bool(row["arguments"]) == (label != "argument")
        if row["arguments"]:
            assert bool(row["arguments"][0]["formal"]) == (label != "formal")
        assert bool(row["returns"]) == (label != "return")
        assert bool(row["consumers"]) == (label != "assigned")
    report[label] = [dict(provider=r["provider"]["name"], arguments=len(r["arguments"]),
                          formals=sum(bool(a["formal"]) for a in r["arguments"]),
                          returns=len(r["returns"]), consumers=len(r["consumers"])) for r in rows]
    if label == "control":
        lines = events.read_text().splitlines()[:-1]
        for attack in ("owner", "site", "slot", "target-swap", "loss"):
            records = [s.split("\t") for s in lines]
            arg = next(r for r in records if r[:2] == ["edge", "argument"])
            if attack == "loss":
                records.remove(arg)
            elif attack == "target-swap":
                a, b = [r for r in records if r[0] == "symbol-end" and r[2] != "0"][:2]
                a[2], b[2] = b[2], a[2]
            elif attack == "slot":
                next(r for r in records if r[0] == "formal")[3] = "2"
            else:
                arg[4 if attack == "owner" else 5] = "0"
            raw = "".join("\t".join(r)+"\n" for r in records).encode()
            try:
                decode(raw + f"end\t{len(records)}\t{checksum(raw)}\t0\n".encode(), session, cfg, 0)
            except Rejected as exc:
                report[attack] = str(exc)
            else:
                raise AssertionError(attack)
print(json.dumps(report, ensure_ascii=False, indent=2))
