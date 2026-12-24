"""Use disposable trees only. Compare executables, raw bytes, and rollback."""
from pathlib import Path
import json
import os
import re
import subprocess
import shutil
import tempfile
from unittest.mock import patch

import rename_transaction as tx
from routine_preview import ROOT, BIN, build, run


def reject(fn, fragment):
    try:
        fn()
    except (OSError, ValueError) as exc:
        assert fragment in str(exc), exc
        return
    raise AssertionError("unexpected success: " + fragment)


def check_references(tools, work):
    folder = work / "references"
    shutil.copytree(ROOT / "tests/ast/hooks/project", folder, ignore=shutil.ignore_patterns(".hbmk"))
    project = folder / "example.hbp"
    with (folder / "dispatch.ch").open("a") as f:
        f.write('#include "update.ch"\n')
    header = folder / "update.ch"
    # Unescaped brackets in the result are an optional PP clause.
    header.write_text(r"#xcommand UPDATEFIRST <items> => Bump( @<items>\[ 1 \] )" + "\n")
    with (folder / "service.prg").open("a") as f:
        f.write('PROCEDURE Bump( n )\n   IF ValType( n ) == "N"\n      n += 10\n   ENDIF\n   RETURN\n')
    main = folder / "app.prg"
    body = """   LOCAL a := { 1, 2 }, x
   FOR EACH x IN @a
      x += 1
   NEXT x
   UPDATEFIRST a
   OutStd( hb_ntos( a[ 1 ] ), hb_ntos( a[ 2 ] ) )
"""
    main.write_text(main.read_text().replace("   DISPATCH LeftSide", body + "   DISPATCH LeftSide"))
    with (folder / "leftside.prg").open("a") as f:
        f.write("PROCEDURE Other()\n   LOCAL a := { 5 }\n   UPDATEFIRST a\n   RETURN\n")

    def output():
        exe = work / "references_exe"
        run(BIN / "hbmk2", project.name, "-gtstd", "-q0", "-quiet", "-o" + str(exe), cwd=folder)
        return run(exe, cwd=work)

    literal = header.read_text()
    header.write_text(literal.replace(r"\[", "[").replace(r"\]", "]"))
    assert output().strip() == b"2 3LLRRP!P"
    header.write_text(literal)
    expected = output()
    assert expected.strip() == b"12 3LLRRP!P", expected
    original = tx.manifest(folder)
    session = tx.TransactionSession(tools, project, work / "ref-session")
    for module, old, new, site, sites in (
        ("app.prg", "a", "items", ["app.prg", 4, 9],
         [("app.prg", line, col, 1) for line, col in [(4, 9), (5, 18), (8, 15), (9, 20), (9, 39)]]),
        ("service.prg", "Bump", "Increment", None,
         [("service.prg", 6, 10, 4), ("update.ch", 1, 33, 4)]),
    ):
        response = session.request(dict(op="plan", module=module, old=old, new=new, variable=site))
        plan = response["plan"]
        assert [e["site"] for e in plan["edits"]] == sites, plan["edits"]
        if not site:
            assert plan["edits"][1]["occurrences"] == 2
        assert tx.manifest(folder) == original
        generation = response["generation"]
        for op in ("apply", "undo"):
            result = session.request(dict(op=op, generation=generation, revision=plan["revision"]))
            generation += 1
            assert result["ready"] and result["generation"] == generation
            fresh = tx.IndexSession(tools, project, work / (new + op))
            fresh.refresh()
            assert session.index == fresh.index
            assert output() == expected
        assert tx.manifest(folder) == original
    print("OK FOR EACH @array, shared CH by-reference calls, cold index, executable and undo")


def check_class_profile(tools, work):
    folder = work / "class-profile"
    shutil.copytree(ROOT / "tests/ast/hooks/roles", folder, ignore=shutil.ignore_patterns(".hbmk"))
    project = folder / "roles.hbp"
    profile = project.read_text()
    header = folder / "roles.ch"
    header.write_text("#ifdef SHARED_SELECTOR\n" + header.read_text() +
                      "#else\n#xcommand REPORT <obj> USING <fn> => OutStd( <fn>(), <obj>:Price() )\n#endif\n")

    def output():
        exe = work / "class-demo"
        run(BIN / "hbmk2", project.name, "-gtstd", "-quiet", "-q0", "-o" + str(exe), cwd=folder)
        return run(exe, cwd=work).strip()

    args = "service.prg", "Price", "QuotePrice"
    assert output() == b"function original"
    original = tx.manifest(folder)
    plan = tx.validate(tools, project, *args)[0]
    assert [e["site"][0] for e in plan["edits"]] == ["app.prg", "service.prg"]
    rid = plan["revision"]
    project.write_text(profile + "-DSHARED_SELECTOR\n")
    active = tx.manifest(folder)
    reject(lambda: tx.execute(tools, project, rid, *args), "shared-origin")
    assert tx.manifest(folder) == active and not tx.journal_for(project, rid).exists()
    assert output() == b"function Price original"
    project.write_text(profile)
    tx.execute(tools, project, rid, *args)
    assert output() == b"function original"
    assert tx.manifest(folder)["roles.ch"] == original["roles.ch"]
    tx.execute(None, project, rid, undo=True)
    assert tx.manifest(folder) == original and output() == b"function original"
    print("OK active profile rejects shared class selector, literal selector preserved")


def check_contextual(tools, work):
    folder = work / "contextual"
    folder.mkdir()
    project = folder / "loops.hbp"
    source = folder / "contextual.prg"
    shutil.copyfile(ROOT / "tests/ast/hooks/contextual.prg", source)

    def output():
        exe = work / "contextual_exe"
        run(BIN / "hbmk2", project.name, "-gtstd", "-q0", "-quiet", "-o" + str(exe), cwd=folder)
        return run(exe, cwd=work).strip()

    for flags in ("", "-u\n"):
        project.write_text(flags + source.name + "\n")
        assert output() == b"135"
        before = tx.manifest(folder)
        for name, new, positions in (
            ("step", "stride", [(2, 9), (3, 25), (6, 7), (7, 8)]),
            ("to", "limit", [(2, 20), (3, 17), (8, 7), (9, 8)]),
        ):
            args = source.name, name, new, (source.name, *positions[0])
            plan = tx.validate(tools, project, *args)[0]
            assert [e["site"] for e in plan["edits"]] == [
                (source.name, line, col, len(name)) for line, col in positions]
            rid = plan["revision"]
            tx.execute(tools, project, rid, *args)
            assert output() == b"135"
            tx.execute(None, project, rid, undo=True)
            assert tx.manifest(folder) == before and output() == b"135"
    print("OK contextual STEP and TO, FOR delimiters, NEXT, executable and undo in both profiles")


def check_indexed_text(tools, work):
    folder = work / "indexing"
    shutil.copytree(ROOT / "tests/ast/hooks/indexing", folder, ignore=shutil.ignore_patterns(".hbmk"))
    project = folder / "index.hbp"

    def output():
        exe = work / "indexed_text"
        run(BIN / "hbmk2", project.name, "-gtstd", "-q0", "-quiet", "-o" + str(exe), cwd=folder)
        return run(exe, cwd=work).strip()

    # The first call catches BASE/1068. The same code runs again with [] installed.
    assert output() == b"1068b c"
    original = tx.manifest(folder)
    for name, new, declaration, use in (("n", "position", (12, 20), (14, 25)),
                                        ("i", "offset", (13, 9), (15, 18))):
        args = "use.prg", name, new, ("use.prg", *declaration)
        plan = tx.validate(tools, project, *args)[0]
        assert [e["site"] for e in plan["edits"]] == [
            ("use.prg", *declaration, 1), ("use.prg", *use, 1)]
        rid = plan["revision"]
        tx.execute(tools, project, rid, *args)
        assert output() == b"1068b c"
        tx.execute(None, project, rid, undo=True)
        assert tx.manifest(folder) == original and output() == b"1068b c"
    print("OK -ks string indexes, captured parameter, scalar operator dispatch and undo")


def check_discarded(tools, work):
    folder = work / "discarded"
    folder.mkdir()
    project = folder / "discarded.hbp"
    project.write_text("-ks-\nmain.prg\nworker.prg\n")
    header = folder / "shared.ch"
    header.write_text(r"#xtranslate PICK( <first>, <second> ) => { <first>, <second> }\[1\]" + "\n")
    main = folder / "main.prg"
    main.write_text("""#include "shared.ch"
PROCEDURE Main()
   OutStd( hb_ntos( Demo( 4, 5 ) ), hb_ntos( Worker( 6, 7 ) ) )
   RETURN
FUNCTION Demo(a,b)
   RETURN PICK(a,b+1) + iif(.F.,b,a) + Eval({|| iif(.T.,a,b)}) + Eval({|b| iif(.T.,a,b)},99)
""")
    worker = folder / "worker.prg"
    worker.write_text('#include "shared.ch"\nFUNCTION Worker(a,b)\n   RETURN PICK(a,b)\n')

    def output():
        exe = work / "discarded_exe"
        run(BIN / "hbmk2", project.name, "-gtstd", "-q0", "-quiet", "-o" + str(exe), cwd=folder)
        return run(exe, cwd=work).strip()

    expected = b"16 6"
    assert output() == expected
    original = tx.manifest(folder)
    # The outer parameter also appears in a discarded part of a closure.
    # The shadowing block parameter and its deleted use are different symbols.
    line = main.read_text().splitlines()[5]
    for site, columns in (
        (("main.prg", 5, 16), [(5, 16), (6, line.index("PICK(a,b+1)") + 7),
                              (6, line.index(".F.,b") + 4), (6, line.index(".T.,a,b") + 6)]),
        (("main.prg", 6, line.index("{|b|") + 2),
         [(6, line.index("{|b|") + 2), (6, line.rindex(".T.,a,b") + 6)]),
    ):
        args = "main.prg", "b", "renamed", site
        plan = tx.validate(tools, project, *args)[0]
        assert [edit["site"] for edit in plan["edits"]] == [
            ("main.prg", row, col, 1) for row, col in columns], plan
        rid = plan["revision"]
        tx.execute(tools, project, rid, *args)
        assert output() == expected and tx.manifest(folder)["worker.prg"] == original["worker.prg"]
        tx.execute(None, project, rid, undo=True)
        assert tx.manifest(folder) == original and output() == expected

    # Reproduce the original literal cases and verify that even an unused
    # variable mentioned in a discarded closure receives no VM capture slot.
    probe = work / "discarded-probe"
    probe.mkdir()
    source = probe / "unused.prg"
    source.write_text("FUNCTION Demo(a)\n   LOCAL b\n   RETURN Eval({|| {a,b}[1]})\n")
    log = probe / "events.jsonl"
    flags = [source.name, "-n", "-m", "-ks-", "-w3", "-gh", "-q0"]
    control = subprocess.run([BIN / "harbour", *flags, "-ocontrol.hrb"], cwd=probe,
                             capture_output=True, check=True)
    observed = subprocess.run([tools / "bindings", log, *flags, "-oobserved.hrb"], cwd=probe,
                              capture_output=True, check=True)
    warnings = lambda result: re.findall(rb"Warning W[^\r\n]+", result.stdout + result.stderr)
    assert warnings(control) == warnings(observed)
    assert any(b"W0003" in msg and b"'B'" in msg for msg in warnings(control))
    assert (probe / "control.hrb").read_bytes() == (probe / "observed.hrb").read_bytes()
    events = [json.loads(row) for row in log.read_bytes().splitlines()]
    declaration, = [event for event in events if event["event"] == "declaration" and event["name"] == "B"]
    discarded, = [event for event in events if event["event"] == "discardedBinding" and event["name"] == "B"]
    assert discarded["symbol"] == declaration["symbol"] and discarded["captured"] and "slot" not in discarded
    assert not any(event["event"] == "binding" and event["symbol"] == declaration["symbol"] for event in events)

    # A literal CH token is expanded to different declarations in two modules.
    header.write_text(r"#xtranslate PICK( <first>, <second> ) => { <first>, b }\[1\]" + "\n")
    reject(lambda: tx.validate(tools, project, "worker.prg", "b", "renamed",
                               ("worker.prg", 2, 18)), "shared-origin")
    print("OK discarded variable identities, CH captures, closure shadowing and undo")


def check(tools, work):
    check_discarded(tools, work)
    check_indexed_text(tools, work)
    check_contextual(tools, work)
    check_class_profile(tools, work)
    check_references(tools, work)
    folder = work / "app"
    folder.mkdir()
    project = folder / "demo.hbp"
    project.write_text("app.prg\nworker.prg\n")
    main = folder / "app.prg"
    worker = folder / "worker.prg"
    header = folder / "route.ch"
    main.write_bytes(b'#include "route.ch"\r\nPROCEDURE Main()\r\n   LOCAL p := @Compute()\r\n'
                     b'   REPORT 2\r\n   OutStd( Eval( p, 3 ) )\r\n   DO Finish\r\n   RETURN\r\n')
    header.write_bytes(b'#xcommand REPORT <n> => OutStd( Compute( <n> ) )\r\n')
    worker.write_bytes(b'FUNCTION Compute( nArg )\r\n   LOCAL nBase := nArg + 1\r\n'
                       b'   LOCAL b := {| nArg | nArg + nBase }\r\n   STATIC nStep := 1\r\n'
                       b'   RETURN Helper( Eval( b, nStep ) )\r\nSTATIC FUNCTION Helper( x )\r\n'
                       b'   RETURN x\r\nPROCEDURE Finish()\r\n   OutStd( "!" )\r\n   RETURN\r\n// \xe9\r\n')
    def output():
        exe = work / "example"
        run(BIN / "hbmk2", project.name, "-gtstd", "-q0", "-quiet", "-o" + str(exe), cwd=folder)
        return run(exe, cwd=work)
    expected = output()
    assert expected.strip().endswith(b"!")
    for old, new, site in (("nArg", "nInput", (1, 18)), ("nBase", "nStart", (2, 9)),
                           ("nArg", "nBlock", (3, 17)), ("nStep", "nDelta", (4, 10)),
                           ("Helper", "FormatResult", None), ("Finish", "FinishOrder", None),
                           ("Compute", "Calculate", None)):
        args = ("worker.prg", old, new, ("worker.prg", *site) if site else None)
        original = tx.manifest(folder)
        plan = tx.validate(tools, project, *args)[0]
        rid = plan["revision"]
        assert tx.manifest(folder) == original
        assert tx.execute(tools, project, rid, *args)["status"] == "applied"
        assert new.encode() in worker.read_bytes() and worker.read_bytes().endswith(b"// \xe9\r\n")
        if new == "Calculate":
            assert new.encode() in header.read_bytes() and b"@Calculate()" in main.read_bytes()
        if new == "nInput":
            assert b"| nArg | nArg + nBase" in worker.read_bytes()
        assert output() == expected
        tx.execute(None, project, rid, undo=True)
        assert tx.manifest(folder) == original
        print("OK", new, len(plan["edits"]), "edits, executable and undo")
    rid = tx.validate(tools, project, *args)[0]["revision"]
    saved = header.read_bytes()
    header.write_bytes(saved + b"// changed\n")
    reject(lambda: tx.execute(tools, project, rid, *args), "stale revision")
    header.write_bytes(saved)
    real = tx.replace
    calls = []

    def fail_second(*item):
        calls.append(item[0])
        if len(calls) == 2:
            raise OSError("injected write failure")
        real(*item)

    with patch.object(tx, "replace", fail_second):
        reject(lambda: tx.execute(tools, project, rid, *args), "injected")
    assert len(calls) == 3 and tx.manifest(folder) == original
    tx.execute(tools, project, rid, *args)
    saved = main.read_bytes()
    main.write_bytes(saved + b"// user edit\n")
    reject(lambda: tx.execute(None, project, rid, undo=True), "newer edits")
    main.write_bytes(saved)
    tx.execute(None, project, rid, undo=True)
    assert tx.manifest(folder) == original
    print("OK stale plan, injected failure, newer edits and recovery")
    # An abrupt child exit bypasses the Python exception handler. Recover from disk.
    def interrupt(*item):
        real(*item)
        os._exit(37)

    pid = os.fork()
    if pid == 0:
        tx.replace = interrupt
        tx.execute(tools, project, rid, *args)
        os._exit(1)
    assert os.waitpid(pid, 0)[1] == (37 << 8)
    assert tx.manifest(folder) != original and tx.journal_for(project, rid).is_file()
    tx.execute(None, project, rid, undo=True)
    assert tx.manifest(folder) == original
    session = tx.TransactionSession(tools, project, work / "session")
    initial = session.request(dict(op="plan", module="worker.prg", old="Compute", new="Calculate"))
    assert initial["plan"]["revision"] == rid
    reject(lambda: session.request(dict(op="apply", generation=0, revision=rid)), "generation")
    applied = session.request(dict(op="apply", generation=1, revision=rid))
    assert applied["ready"] and applied["generation"] == 2
    assert len(session.request(dict(op="find", name="Calculate", generation=2))["rows"]) == 3
    restored = session.request(dict(op="undo", generation=2, revision=rid))
    assert restored["ready"] and restored["generation"] == 3
    assert not session.request(dict(op="find", name="Calculate", generation=3))["rows"]
    assert tx.manifest(folder) == original
    print("OK interrupted writer recovery and refreshed index after apply and undo")
    # A write can succeed even when the subsequent index refresh fails.
    response = session.request(dict(op="plan", module="worker.prg", old="Compute", new="Calculate"))
    assert response["plan"]["revision"] == rid
    generation = response["generation"]
    for op, status, name in (("apply", "applied", "Calculate"), ("undo", "restored", "Compute")):
        with patch("index_session.scan", side_effect=OSError("index offline")):
            result = session.request(dict(op=op, generation=generation, revision=rid))
        assert result["status"] == status and result["refreshError"] == "index offline"
        assert not result["ready"] and result["generation"] == generation
        assert tx.journal_for(project, rid).exists() == (op == "apply")
        assert (tx.manifest(folder) == original) == (op == "undo")
        reject(lambda: session.request(dict(op="find", generation=generation, name=name)), "refresh required")
        generation += 1
        assert session.request(dict(op="refresh"))["generation"] == generation
        fresh = tx.IndexSession(tools, project, work / ("fresh-" + op))
        fresh.refresh()
        assert session.index == fresh.index
        assert len(session.request(dict(op="find", generation=generation, name=name))["rows"]) == 3
    print("OK failed refresh after successful apply and undo, suspended reads and cold index")

    # Stop undo after one replacement. A second undo must skip restored files.
    tx.execute(tools, project, rid, *args)
    changed = tx.manifest(folder)
    pid = os.fork()
    if pid == 0:
        tx.replace = interrupt
        tx.execute(None, project, rid, undo=True)
        os._exit(1)
    assert os.waitpid(pid, 0)[1] == (37 << 8)
    partial = tx.manifest(folder)
    assert partial != original and partial != changed and tx.journal_for(project, rid).is_file()
    tx.execute(None, project, rid, undo=True)
    assert tx.manifest(folder) == original and not tx.journal_for(project, rid).exists()
    print("OK interrupted undo resumed from the same journal")

    # Tokens in two different command bodies plus a reference in the PRG.
    cmd = work / "commands"
    cmd.mkdir()
    commands = cmd / "commands.hbp"
    commands.write_text("entry.prg\n")
    rules = cmd / "commands.ch"
    rules.write_text('#xcommand STARTCOUNT => LOCAL nCount := 0\n'
                     '#xcommand INCREMENT => nCount := nCount + 1\n')
    entry = cmd / "entry.prg"
    entry.write_text('#include "commands.ch"\nPROCEDURE Main()\n   STARTCOUNT\n'
                     '   INCREMENT\n   OutStd( nCount )\n   RETURN\n')
    site = ("commands.ch", 1, rules.read_bytes().index(b"nCount"))
    args = ("entry.prg", "nCount", "nTotalCount", site)
    original = tx.manifest(cmd)
    plan = tx.validate(tools, commands, *args)[0]
    assert len(plan["edits"]) == 4
    rid = plan["revision"]
    tx.execute(tools, commands, rid, *args)
    assert rules.read_bytes().count(b"nTotalCount") == 3
    assert b"nTotalCount" in entry.read_bytes()
    tx.execute(None, commands, rid, undo=True)
    assert tx.manifest(cmd) == original
    with entry.open("a") as f:
        f.write("PROCEDURE More()\n   STARTCOUNT\n   INCREMENT\n   RETURN\n")
    reject(lambda: tx.validate(tools, commands, *args), "expected one declaration")
    print("OK CH variable, folded reference, repeated command ambiguity")
    loops = work / "loops"
    loops.mkdir()
    loop_project = loops / "loops.hbp"
    code = loops / "nested.prg"
    code.write_text("FUNCTION Demo( a, n )\n   LOCAL i, j, x\n"
                    "   FOR i = 1 TO n\n      FOR j := 1 TO n\n         x := j + i\n"
                    "      NEXT i\n   NEXT i\n   FOR EACH x IN a\n      j := x\n"
                    "   NEXT x\n   RETURN j\n")
    for flags in ("", "-u\n"):
        loop_project.write_text(flags + "nested.prg\n")
        before = tx.manifest(loops)
        for old, new, col, expected_lines in (("i", "nOuter", 9, [2, 3, 5, 7]),
                                               ("x", "item", 15, [2, 5, 8, 9, 10])):
            args = ("nested.prg", old, new, ("nested.prg", 2, col))
            plan = tx.validate(tools, loop_project, *args)[0]
            assert [e["site"][1] for e in plan["edits"]] == expected_lines, plan
            rid = plan["revision"]
            tx.execute(tools, loop_project, rid, *args)
            assert code.read_text().splitlines()[5] == "      NEXT i"
            tx.execute(None, loop_project, rid, undo=True)
            assert tx.manifest(loops) == before
    print("OK matching NEXT, mismatched inner NEXT and FOR EACH with and without std.ch")
    http = work / "http"
    shutil.copytree(ROOT / "extras/httpsrv", http, ignore=shutil.ignore_patterns(".hbmk"))
    prj = http / "uhttpd.hbp"
    original = tx.manifest(http)
    args = ("_cookie.prg", "uhttpd_CookieNew", "uhttpd_CreateCookie")
    rid = tx.validate(tools, prj, *args)[0]["revision"]
    tx.execute(tools, prj, rid, *args)
    for file in ("_cookie.prg", "_session.prg"):
        assert b"uhttpd_CreateCookie" in (http / file).read_bytes()
    tx.execute(None, prj, rid, undo=True)
    assert tx.manifest(http) == original
    print("OK HTTP two-file apply and undo")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        tools = Path(tmp)
        build(tools)
        check(tools, tools)
