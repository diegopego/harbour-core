"""Native compiler events, Harbour observer and HRB parity on Linux/GCC."""
from collections import Counter
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile

from hbp_profile import BIN, discover
from routine_preview import ScanCache, preview, scan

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
    assert events[0] == {"version": 7, "event": "begin"}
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


def check_symbols(events):
    symbols = {}
    refs = []
    for e in events:
        if e["event"] == "declaration":
            assert e["symbol"] and e["symbol"] not in symbols
            symbols[e["symbol"]] = e
        elif e["event"] in ("binding", "discardedBinding"):
            if e["symbol"]:
                assert symbols[e["symbol"]]["name"] == e["name"], e
            if e["event"] == "binding":
                refs.append(e)
            else:
                assert "slot" not in e, e
    return symbols, refs


with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    run("sh", HERE / "build-probe.sh", work, "--hooks")
    audit = work / "audit"
    run(BIN / "hbmk2", "audit.hbp", "-q0", "-quiet", "-o" + str(audit), cwd=DEMO)
    log = work / "ast.jsonl"
    # The PP prepares tokens before their consumption, on demand. The compiler
    # has already emitted the first call when the later include opens.
    (work / "order.prg").write_text(
        '#define TARGET AlphaTarget\nFUNCTION Demo()\n   LOCAL nBefore := TARGET()\n'
        '   LOCAL nAfter\n#include "switch.ch"\n   nAfter := TARGET()\n   RETURN nBefore + nAfter\n')
    (work / "switch.ch").write_text('#undef TARGET\n#define TARGET BetaTarget\n')
    first = compile_events(work, "order.prg", ["-n"])
    ppo = work / "order.ppo"
    assert not ppo.exists()
    baseline = (work / "unit.hrb").read_bytes()
    traced = compile_events(work, "order.prg", ["-n", "-p"])
    assert traced == first and baseline == (work / "unit.hrb").read_bytes()
    assert b"nBefore := AlphaTarget()" in ppo.read_bytes() and b"nAfter := BetaTarget()" in ppo.read_bytes()
    names = {e["slot"]: e["name"] for e in first if e["event"] == "routine"}
    sequence = []
    for e in first:
        if e["event"] == "input":
            sequence.append(e["file"])
        elif e["event"] == "expand":
            sequence.append(e["type"])
        elif e["event"] == "routineUse":
            sequence.append(names[e["slot"]])
    assert sequence == ["order.prg", "define", "ALPHATARGET", "switch.ch", "define", "BETATARGET"], sequence
    print("OK on-demand PP, emitted call before later include, identical events and HRB with -p")

    events = compile_events(DEMO, "orders.prg", ["-n"])
    sources = {e["id"]: e for e in events if e["event"] == "source"}
    comparison, write, direct = [e["tree"] for e in events if e["event"] == "expression" and e["tree"]["kind"] == "binary"]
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
    for bad in (complete.rsplit(b'{"event":"commit"}', 1)[0], complete.replace(b'"version":7', b'"version":8')):
        log.write_bytes(bad)
        assert not run(audit, log, success=False)
    chain = compile_events(DEMO, "payments.prg", ["-n"])
    parent, child = [e for e in chain if e["event"] == "expand"]
    assert child["parent"] == parent["id"] and child["caller"] == parent["use"] != child["use"]
    assert run(audit, log).strip() == b"payments.prg:5 WRITE NBALANCE via business.ch:1"
    (work / "invoice.prg").write_text('PROCEDURE Test( a, x )\nx := Invoice( a[ 1 ], "A", .T., NIL )\nRETURN\n')
    calls = compile_events(work, "invoice.prg", ["-n"])
    call, = [e["tree"]["right"] for e in calls if e["event"] == "expression" and e["tree"]["kind"] == "binary"]
    assert call["kind"] == "call" and call["callee"]["name"] == "INVOICE"
    index, text, flag, nil = call["arguments"]["items"]
    assert index["kind"] == "index" and index["index"]["value"] == 1
    assert text["bytesHex"] == "41" and flag["value"] is True and nil["kind"] == "nil"
    (work / "send.prg").write_text("PROCEDURE Test( obj, x )\nx := obj:Total( x )\nRETURN\n")
    sends = compile_events(work, "send.prg", ["-n"])
    send, = [e["tree"]["right"] for e in sends if e["event"] == "expression" and e["tree"]["kind"] == "binary"]
    assert send["kind"] == "send" and send["receiver"]["name"] == "OBJ"
    assert send["selector"]["name"] == "TOTAL" and send["arguments"]["items"][0]["name"] == "X"
    (work / "broken.prg").write_text("PROCEDURE Main()\nLOCAL a\na := 1\nIF\n")
    failed = compile_events(work, "broken.prg", ["-n"], success=False)
    assert any(e["event"] == "expression" for e in failed) and not run(audit, log, success=False)
    print("OK native trees, source bytes, nested PP, Harbour hook and incomplete streams", flush=True)

    missing = Counter()
    scopes = compile_events(DEMO, "scopes.prg", ["-n"])
    assert scopes == compile_events(DEMO, "scopes.prg", ["-n"])
    symbols, refs = check_symbols(scopes)
    saved = [s["symbol"] for s in symbols.values() if s["name"] == "NSAVED"]
    assert len(saved) == 2 and [r["symbol"] for r in refs if r["name"] == "NSAVED"] == [s for s in saved for _ in range(2)]
    common, = [s for s in symbols.values() if s["name"] == "NFILE"]
    assert common["kind"] == "static" and common["origin"] != 0
    assert [r["symbol"] for r in refs if r["name"] == "NFILE"] == [common["symbol"]] * 3
    shared = [s for s in symbols.values() if s["name"] == "NSHARED"]
    assert len(shared) == 2 and shared[0]["origin"] == shared[1]["origin"] != 0
    assert [s["owner"] for s in shared] == ["FIRSTSCOPE", "SECONDSCOPE"]
    params = [s for s in symbols.values() if s["name"] == "NVALUE"]
    assert [s["kind"] for s in params] == ["parameter", "blockParameter", "blockParameter", "parameter"]
    assert len({s["origin"] for s in params}) == 4 and all(s["slot"] == 1 for s in params)
    assert [r["symbol"] for r in refs if r["captured"]] == [shared[0]["symbol"]] * 2
    assert [r["symbol"] for r in refs if r["name"] == "NVALUE"] == [params[i]["symbol"] for i in (0, 1, 2, 0, 3)]
    bumps = [e["tree"] for e in scopes if e["event"] == "expression" and e["tree"].get("expansion")]
    assert len(bumps) == 2
    for tree, decl in zip(bumps, shared):
        for leaf, folded in ((tree["left"], False), (tree["right"]["left"], True)):
            ref, = [r for r in refs if r["node"] == leaf["node"]]
            assert ref["symbol"] == decl["symbol"] and ref["folded"] == folded
            assert ref["origin"] == leaf["origin"] != 0
    lookup = work / "lookup"
    run(BIN / "hbmk2", "lookup.prg", "hooks.prg", "-gtstd", "-w3", "-es2", "-o" + str(lookup), "-q0", "-quiet", cwd=DEMO)
    result = [json.loads(row) for row in run(lookup, log, str(shared[0]["symbol"])).splitlines()]
    assert len(result) == 6 and all(row[0] == "FIRSTSCOPE" for row in result), result
    assert sum(row[2] for row in result) == 2
    assert any(row[1] == "scopes.ch" for row in result)
    broken = log.read_bytes().replace(b'"event":"binding","symbol":1,', b'"event":"binding","symbol":9999,')
    assert broken != log.read_bytes()
    log.write_bytes(broken)
    assert not run(lookup, log, str(shared[0]["symbol"]), success=False)
    print("OK block shadowing, captures, same CH origin, folded nodes and replay")
    indexer = work / "indexer"
    run(BIN / "hbmk2", "routines.prg", "hooks.prg", "-gtstd", "-w3", "-es2",
        "-o" + str(indexer), "-q0", "-quiet", cwd=DEMO)

    def query(paths):
        return [json.loads(row) for row in run(indexer, *paths).splitlines()]

    demo = DEMO / "project"
    program = work / "dispatch"
    run(BIN / "hbmk2", "example.hbp", "-gtstd", "-q0", "-quiet", "-o" + str(program), cwd=demo)
    assert run(program) == b"LLRRP!P"
    paths = []
    for module in (demo / "example.hbp").read_text().splitlines():
        events = compile_events(demo, module, ["-n"])
        paths.append(work / (module + ".log"))
        log.rename(paths[-1])
    rows = query(paths)
    shared_calls = [r for r in rows if r["name"] == "PRICE" and r["site"]["file"] == "dispatch.ch"]
    assert len({(r["site"]["line"], r["site"]["column"]) for r in shared_calls}) == 1
    assert [(r["status"], r["targets"][0][0]) for r in shared_calls] == [
        ("project", 4), ("static", 2), ("static", 3)]
    address, = [r for r in rows if r["kind"] == "address"]
    assert address["targets"] == shared_calls[0]["targets"] and address["site"]["line"] == 3
    for name, target in (("LEFTSIDE", 2), ("RIGHTSIDE", 3), ("FINISH", 4)):
        row, = [r for r in rows if r["name"] == name]
        assert row["targets"][0][0] == target and row["site"]["file"] == "app.prg"
    assert all(r["status"] == "external" for r in rows if r["name"] == "OUTSTD")
    (work / "duplicate.prg").write_text('FUNCTION Price()\nRETURN "duplicate"\n')
    compile_events(work, "duplicate.prg", ["-n"])
    changed = query(paths + [log])
    assert [r["status"] for r in changed if r["name"] == "PRICE"] == [
        "ambiguous", "ambiguous", "static", "static", "static", "static"]
    log.write_bytes(paths[0].read_bytes().replace(b'"event":"routineUse","slot":1,',
                                                  b'"event":"routineUse","slot":9999,'))
    assert not run(indexer, *paths, log, success=False)
    print("OK public, static, DO, address, shared CH, ambiguity and dangling slot")
    # Counterexample only. Change every physical site of the public routine
    # in a disposable copy, even the CH token shared with both statics.
    trial = work / "trial"
    shutil.copytree(demo, trial)
    service = [json.loads(line) for line in paths[3].read_bytes().splitlines()]
    public, = [e for e in service if e["event"] == "routine" and e["name"] == "PRICE"]
    declaration, = [e for e in service if e["event"] == "source" and e["id"] == public["origin"]]
    edits = [declaration] + [r["site"] for r in rows if r["targets"] == [[4, public["slot"]]]]
    assert len(edits) == 3
    for site in edits:
        path = trial / site["file"]
        lines = path.read_bytes().splitlines(keepends=True)
        line, column = site["line"] - 1, site["column"]
        assert lines[line][column:column + site["length"]] == b"Price"
        lines[line] = lines[line][:column] + b"QuotePrice" + lines[line][column + site["length"]:]
        path.write_bytes(b"".join(lines))
    changed_program = work / "changed"
    run(BIN / "hbmk2", "example.hbp", "-gtstd", "-q0", "-quiet", "-o" + str(changed_program), cwd=trial)
    assert run(changed_program) == b"PLPRP!P"
    print("Confirmed shared CH rename compiles but changes LLRRP!P to PLPRP!P")
    # The same physical call must not be edited for just one of three targets.
    project = demo / "example.hbp"
    for owner in ("service.prg", "leftside.prg", "rightside.prg"):
        plan = preview(work, project, owner, "Price", "QuotePrice")
        assert plan["status"] == "shared-origin" and "edits" not in plan, plan
        conflict, = plan["conflicts"]
        assert conflict["site"] == ("dispatch.ch", 2, 33, 5)
        assert [use[3][0][0] for use in conflict["uses"]] == ["service.prg", "leftside.prg", "rightside.prg"]
    assert preview(work, project, "leftside.prg", "LeftSide", "RightSide")["status"] == "name-in-use"
    plan = preview(work, project, "service.prg", "Finish", "FinishOrder")
    assert [e["site"][0] for e in plan["edits"]] == ["app.prg", "service.prg"]

    # Remove both local shadows in a copy. Three expansions now share a target.
    uniform = work / "uniform"
    shutil.copytree(demo, uniform, ignore=shutil.ignore_patterns(".hbmk"))
    for filename in ("leftside.prg", "rightside.prg"):
        path = uniform / filename
        path.write_bytes(path.read_bytes().replace(b"STATIC FUNCTION Price()", b"STATIC FUNCTION ReservedPrice()"))
    project = uniform / "example.hbp"
    # A different name can silently capture the new calls, despite compiling.
    collision = preview(work, project, "service.prg", "Price", "ReservedPrice")
    assert collision == {"status": "changed-bindings"}, collision
    original = {p: p.read_bytes() for p in uniform.iterdir()}
    plan = preview(work, project, "service.prg", "Price", "QuotePrice")
    assert plan["status"] == "preview" and len(plan["edits"]) == 5, plan
    header, = [e for e in plan["edits"] if e["site"][0] == "dispatch.ch"]
    assert header["occurrences"] == 3
    assert original == {p: p.read_bytes() for p in uniform.iterdir()}
    for stage in ("before", "after"):
        exe = work / stage
        run(BIN / "hbmk2", project.name, "-gtstd", "-q0", "-quiet", "-o" + str(exe), cwd=uniform)
        assert run(exe) == b"PPPPP!P"
        if stage == "before":
            for edit in reversed(plan["edits"]):
                filename, line, col, size = edit["site"]
                path = uniform / filename
                lines = path.read_bytes().split(b"\n")
                data = lines[line - 1]
                assert data[col:col + size] == edit["old"].encode()
                lines[line - 1] = data[:col] + edit["new"].encode() + data[col + size:]
                path.write_bytes(b"\n".join(lines))
    plan = preview(work, ROOT / "extras/httpsrv/uhttpd.hbp", "_cookie.prg",
                   "uhttpd_CookieNew", "uhttpd_CreateCookie")
    assert plan["status"] == "preview", plan
    assert [e["site"][0] for e in plan["edits"]] == ["_cookie.prg", "_session.prg"]
    http_plan = plan
    print("OK shared-origin conflict, capture after rename, CH deduplication, DO and HTTP preview")
    # One argument feeds a direct call, a displayed string and a method.
    roles_dir = DEMO / "roles"
    mixed = work / "mixed"
    shutil.copytree(roles_dir, mixed, ignore=shutil.ignore_patterns(".hbmk"))
    def role_plan():
        return preview(work, mixed / "roles.hbp", "service.prg", "Price", "QuotePrice")

    plan = role_plan()
    assert plan["status"] == "shared-origin" and "edits" not in plan, plan
    conflict, = plan["conflicts"]
    assert conflict["site"] == ("app.prg", 4, 18, 5)
    assert conflict["roles"] == [("app.prg", "text"), ("app.prg", "selector")]
    assert conflict["uses"][0][1] == "call"
    for stage, expected in (("original", b"function Price original"),
                            ("redirected", b"function QuotePrice redirected")):
        exe = work / stage
        run(BIN / "hbmk2", "roles.hbp", "-gtstd", "-q0", "-quiet", "-o" + str(exe), cwd=mixed)
        assert run(exe) == expected
        if stage == "original":
            for filename in ("app.prg", "service.prg"):
                path = mixed / filename
                path.write_bytes(path.read_bytes().replace(b"Price", b"QuotePrice"))
    for filename in ("app.prg", "service.prg"):
        shutil.copyfile(roles_dir / filename, mixed / filename)
    for expr, role in (('<"fn">', "text"), ('#<fn>', "text"), ('<(fn)>', "text"),
                       ('<obj>:<fn>()', "selector"), ('<obj>:Price()', None)):
        (mixed / "roles.ch").write_text(
            '#xcommand REPORT <obj> USING <fn> => OutStd( <fn>(), ' + expr + ' )\n')
        plan = role_plan()
        if role:
            assert plan["status"] == "shared-origin" and plan["conflicts"][0]["roles"] == [
                ("app.prg", role)], (expr, plan)
        else:
            assert plan["status"] == "preview" and len(plan["edits"]) == 2, plan
    print("OK shared call/text/selector, three string markers and independent literal selector")
    # Use the compiler's opened files, including empty and transitive headers.
    cached = work / "cached"
    shutil.copytree(demo, cached, ignore=shutil.ignore_patterns(".hbmk"))
    header = cached / "dispatch.ch"
    header.write_bytes(b'#include "nested.ch"\n' + header.read_bytes())
    nested = cached / "nested.ch"
    nested.write_bytes(b"")
    profile = discover(cached / "example.hbp")
    session = ScanCache()

    def verify(expected):
        actual = scan(work, cached, profile, session)
        assert session.rebuilt == list(expected), (session.rebuilt, expected)
        assert actual == scan(work, cached, profile)
        return actual[0]

    verify(profile.modules)
    verify([])
    nested.write_bytes(b"// now a comment only\n")
    verify(profile.modules[:3])
    service = cached / "service.prg"
    timestamp = service.stat().st_mtime_ns
    service.write_bytes(service.read_bytes().replace(b"Price", b"Other"))
    os.utime(service, ns=(timestamp, timestamp))
    changed = verify(["service.prg"])
    assert any(owner == "app.prg" and name == "PRICE" and status == "external"
               for _, owner, _, name, status, _ in changed)
    header.write_bytes(header.read_bytes().replace(b'Price()', b'Other()'))
    verify(profile.modules[:3])
    # File creation can change include resolution even when no input changed.
    (cached / "new.ch").write_bytes(b"")
    verify(profile.modules)
    verify([])
    assert preview(work, ROOT / "extras/httpsrv/uhttpd.hbp", "_cookie.prg",
                   "uhttpd_CookieNew", "uhttpd_CreateCookie", incremental=False, compact=False) == http_plan
    print("OK incremental vs full, empty nested CH, same timestamp, external rebinding, new file")
    # A caller can change its target without any change to its own source.
    links = work / "links"
    links.mkdir()
    modules = ["caller.prg", "target.prg", "second.prg", "isolated.prg"]
    (links / "links.hbp").write_text("\n".join(modules) + "\n")
    (links / modules[0]).write_text("FUNCTION Caller()\nRETURN QuotePrice()\n")
    (links / modules[3]).write_text("FUNCTION Unrelated()\nRETURN 1\n")
    declaration = "FUNCTION QuotePrice()\nRETURN 42\n"
    target, second = links / modules[1], links / modules[2]
    target.write_text("FUNCTION BasePrice()\nRETURN 0\n")
    second.write_text("FUNCTION SecondPrice()\nRETURN 2\n")
    config = discover(links / "links.hbp")
    resolver = ScanCache()

    def check_link(rebuilt, rebound, status):
        actual = scan(work, links, config, resolver)
        assert resolver.rebuilt == rebuilt and resolver.rebound == rebound, resolver.rebound
        assert actual == scan(work, links, config)
        row, = [r for r in actual[0] if r[2] == "call"]
        assert row[4] == status, row

    check_link(modules, modules, "external")
    check_link([], [], "external")
    target.write_text(declaration)
    check_link([modules[1]], modules[:2], "project")
    target.write_text("FUNCTION Padding()\nRETURN 1\n" + declaration)
    check_link([modules[1]], modules[:2], "project")
    target.write_text(target.read_text().replace("42", "43"))
    check_link([modules[1]], [modules[1]], "project")
    second.write_text(declaration)
    check_link([modules[2]], [modules[0], modules[2]], "ambiguous")
    target.write_text("FUNCTION BasePrice()\nRETURN 0\n")
    check_link([modules[1]], modules[:2], "project")
    second.write_text("FUNCTION SecondPrice()\nRETURN 2\n")
    check_link([modules[2]], [modules[0], modules[2]], "external")
    print("OK selective rebinding, changed slots, duplicates, removal and unchanged callers")
    resolutions = Counter()
    cross = 0
    bindings = Counter()
    total = partial = 0
    for name in ("tests/ast/ppmatch/projeto/loja.hbp", "contrib/hbtip/hbtip.hbp",
                 "contrib/hbhttpd/hbhttpd.hbp", "extras/hbxlsxml/hbxlsxml.hbp",
                 "extras/httpsrv/uhttpd.hbp", "contrib/xhb/xhb.hbp"):
        project = ROOT / name
        profile = discover(project)
        count = 0
        paths = []
        for module in profile.modules:
            events = compile_events(project.parent, module, [*profile.options, *("-i" + str(d) for d in profile.includes)])
            paths.append(work / f"module{len(paths)}.log")
            log.replace(paths[-1])
            symbols, refs = check_symbols(events)
            bindings.update(s["kind"] for s in symbols.values())
            bindings.update("linked" if r["symbol"] else "unlinked" for r in refs)
            bindings.update("scope-" + str(r["scope"]) for r in refs if not r["symbol"])
            trees = [e["tree"] for e in events if e["event"] == "expression"]
            count += len(trees)
            for tree in trees:
                reasons = list(gaps(tree))
                partial += bool(reasons)
                missing.update(reasons)
        rows = query(paths)
        resolutions.update(r["status"] for r in rows)
        cross += sum(r["status"] == "project" and r["targets"][0][0] != r["module"] for r in rows)
        total += count
        print(project.name, len(profile.modules), "identical HRBs,", count, "expression events", flush=True)
    print("Routine uses", resolutions, cross, "cross-module")
    print("Native declarations and lookups", bindings)
    print(total, "expression events,", partial, "with opaque nodes")
    print("Opaque nodes by compiler description", missing.most_common(10))

    # Exercise generated C too, including constructs outside the HRB corpus.
    suite = ROOT / "utils/hbtest"
    sources = []
    for module in (suite / "hbtest.hbp").read_text().splitlines():
        if module.endswith(".prg"):
            target = work / Path(module).with_suffix(".c")
            log.unlink(missing_ok=True)
            run(work / "bindings", log, module, "-n", "-q0", "-i" + str(ROOT / "include"),
                "-w3", "-es0", "-kmo", "-o" + str(target), cwd=suite)
            events = [json.loads(line) for line in log.read_bytes().splitlines()]
            assert events[-1]["event"] == "commit"
            check_symbols(events)
            sources.append(target)
    program = work / "tests"
    run(BIN / "hbmk2", *sources, suite / "rt_miscc.c", "-quiet", "-q0", "-gtstd", "-o" + str(program), cwd=work)
    result = run(program, cwd=work)
    assert re.search(rb"Test calls failed:\s+0\b", result), result[-500:]
    print(result[-230:].decode(errors="replace"))
