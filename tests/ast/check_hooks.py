"""Native compiler events, Harbour observer and HRB parity on Linux/GCC."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import tempfile

from hbp_profile import BIN, discover

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEMO = HERE / "hooks"


def run(*args, cwd=ROOT, success=True):
    result = subprocess.run(args, cwd=cwd, capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
    assert (result.returncode == 0) == success, (args, result.stdout[-500:], result.stderr[-500:])
    return result.stdout


def compile_events(folder, module, options, success=True):
    output = work / "unit.hrb"
    log = work / "ast.jsonl"
    log.unlink(missing_ok=True)
    output.unlink(missing_ok=True)
    args = [module, *options, "-gh", "-q0", "-o" + str(output)]
    run(work / "bindings", log, *args, cwd=folder, success=success)
    events = [json.loads(line) for line in log.read_bytes().splitlines()]
    assert events[0] == {"version": 1, "event": "begin"}
    assert (events[-1]["event"] == "commit") == success
    if success:
        hrb = output.read_bytes()
        output.unlink()
        run(BIN / "harbour", *args, cwd=folder)
        assert hrb == output.read_bytes(), module
    return events


def gaps(node):
    if isinstance(node, list):
        for item in node:
            yield from gaps(item)
    elif isinstance(node, dict):
        if node.get("kind") == "opaque":
            yield node.get("description", "depth or missing")
        for child in node.values():
            yield from gaps(child)


with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    run("sh", HERE / "build-probe.sh", work, "--hooks")
    audit = work / "audit"
    run(BIN / "hbmk2", "audit.hbp", "-q0", "-quiet", "-o" + str(audit), cwd=DEMO)
    log = work / "ast.jsonl"
    events = compile_events(DEMO, "orders.prg", ["-n"])
    sources = {e["id"]: e for e in events if e["event"] == "source"}
    comparison, write, direct = [e["tree"] for e in events if e["event"] == "expression"]
    assert [comparison["op"], write["op"], direct["op"]] == ["EQUAL", "ASSIGN", "ASSIGN"]
    assert write["expansion"] == comparison["expansion"] != 0 and not direct["expansion"]
    rhs = write["right"]
    assert rhs["op"] == "PLUS" and rhs["left"]["op"] == "MULT" and rhs["right"]["value"] == 1
    for node, file, spelling in ((comparison, "business.ch", b"="), (write, "business.ch", b"="),
                                 (direct, "orders.prg", b":="), (rhs, "orders.prg", b"+"),
                                 (rhs["left"], "orders.prg", b"*")):
        src = sources[node["origin"]]
        assert src["file"] == file
        line = (DEMO / file).read_bytes().splitlines()[src["line"] - 1]
        start = src["column"]
        assert line[start:start + src["length"]] == spelling
    assert run(audit, log).strip() == b"orders.prg:4 WRITE NTOTAL via business.ch:1"
    complete = log.read_bytes()
    for bad in (complete.rsplit(b'{"event":"commit"}', 1)[0], complete.replace(b'"version":1', b'"version":2')):
        log.write_bytes(bad)
        assert not run(audit, log, success=False)
    chain = compile_events(DEMO, "payments.prg", ["-n"])
    parent, child = [e for e in chain if e["event"] == "expand"]
    assert child["parent"] == parent["id"] and child["caller"] == parent["use"] != child["use"]
    assert run(audit, log).strip() == b"payments.prg:5 WRITE NBALANCE via business.ch:1"
    (work / "invoice.prg").write_text('PROCEDURE Test( a, x )\nx := Invoice( a[ 1 ], "A", .T., NIL )\nRETURN\n')
    calls = compile_events(work, "invoice.prg", ["-n"])
    call, = [e["tree"]["right"] for e in calls if e["event"] == "expression"]
    assert call["kind"] == "call" and call["callee"]["name"] == "INVOICE"
    index, text, flag, nil = call["arguments"]["items"]
    assert index["kind"] == "index" and index["index"]["value"] == 1
    assert text["bytesHex"] == "41" and flag["value"] is True and nil["kind"] == "nil"
    (work / "send.prg").write_text("PROCEDURE Test( obj, x )\nx := obj:Total( x )\nRETURN\n")
    sends = compile_events(work, "send.prg", ["-n"])
    send, = [e["tree"]["right"] for e in sends if e["event"] == "expression"]
    assert send["kind"] == "send" and send["receiver"]["name"] == "OBJ"
    assert send["selector"]["name"] == "TOTAL" and send["arguments"]["items"][0]["name"] == "X"
    (work / "broken.prg").write_text("PROCEDURE Main()\nLOCAL a\na := 1\nIF\n")
    failed = compile_events(work, "broken.prg", ["-n"], success=False)
    assert any(e["event"] == "expression" for e in failed) and not run(audit, log, success=False)
    print("OK native trees, source bytes, nested PP, Harbour hook and incomplete streams", flush=True)

    missing = Counter()
    total = partial = 0
    for name in ("tests/ast/ppmatch/projeto/loja.hbp", "contrib/hbtip/hbtip.hbp",
                 "contrib/hbhttpd/hbhttpd.hbp", "extras/hbxlsxml/hbxlsxml.hbp",
                 "extras/httpsrv/uhttpd.hbp", "contrib/xhb/xhb.hbp"):
        project = ROOT / name
        profile = discover(project)
        count = 0
        for module in profile.modules:
            events = compile_events(project.parent, module, [*profile.options, *("-i" + str(d) for d in profile.includes)])
            trees = [e["tree"] for e in events if e["event"] == "expression"]
            count += len(trees)
            for tree in trees:
                reasons = list(gaps(tree))
                partial += bool(reasons)
                missing.update(reasons)
        total += count
        print(project.name, len(profile.modules), "identical HRBs,", count, "expression events", flush=True)
    print(total, "expression events,", partial, "with opaque nodes")
    print("Opaque nodes by compiler description", missing.most_common(10))
