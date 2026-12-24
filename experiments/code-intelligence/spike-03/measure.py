"""Collect compact differential evidence and timings from the prepared tools."""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import platform
import resource
import shutil
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter

import query
from test_query import client, edit, fixture, point, snapshot_state

HERE = Path(__file__).resolve().parent
KINDS = {"call", "do", "address"}


def command(*args, cwd, success=True):
    result = subprocess.run(args, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    if (result.returncode == 0) != success:
        raise AssertionError((args, result.stdout, result.stderr))
    return result.stdout, result.stderr


def timed(samples, name, fn, *args, **kwargs):
    start = perf_counter()
    result = fn(*args, **kwargs)
    samples.setdefault(name, []).append((perf_counter() - start) * 1000)
    return result


def summarize(samples):
    return {key: dict(n=len(values), median_ms=round(median(values), 3))
            for key, values in samples.items()}


def inspect(work, root, source, flags, name):
    log = root.parent / f"{name}.jsonl"
    hrb = root.parent / f"{name}.hrb"
    log.unlink(missing_ok=True)
    hrb.unlink(missing_ok=True)
    out = command(work / "bindings", log, source, *flags, "-q0", "-gh", "-o" + str(hrb), cwd=root)
    return log.read_bytes(), hrb, out


def compile_exe(work, root, project, name):
    out = root.parent / name
    command(work / "tree/bin/linux/gcc/hbmk2", project, "-gtstd", "-q0", "-quiet",
            "-o" + str(out), cwd=root)
    return out


def native_control(work, location):
    from hrb_check import normalized

    chosen = [
        ("demo", "app.prg"), ("demo", "other.prg"), ("demo", "service.prg"),
        ("new", "local.prg"), ("new", "public.prg"),
    ]
    loader = compile_exe(work, location / "new", "run-hrb.prg", "run-hrb")
    paths, evidence, samples = {}, {}, {}
    for case, module in chosen:
        root = location / case
        basename = f"{case}-{module}"
        include = "-i" + str(work / "tree/include")
        base, p1, extended = [inspect(work / name, root, module, ("-w3", "-n2", include),
                                       f"{basename}-{name}") for name in ("tools", "p1", "observed")]
        events = list(map(json.loads, extended[0].splitlines()))
        new_events = {"earlyCall", "callToken"}
        assert [line for line in extended[0].splitlines()
                if json.loads(line)["event"] not in new_events] == base[0].splitlines()
        assert [line for line in p1[0].splitlines()
                if json.loads(line)["event"] != "earlyCall"] == base[0].splitlines()
        assert base[1].read_bytes() == p1[1].read_bytes() == extended[1].read_bytes()
        assert base[2] == p1[2] == extended[2]
        assert [e for e in map(json.loads, p1[0].splitlines()) if e["event"] == "earlyCall"] == [
            e for e in events if e["event"] == "earlyCall"]
        names = {e["id"]: e for e in events if e["event"] == "source"}
        observed = [dict(name=e["name"], line=names.get(e["origin"], {}).get("line"),
                         join=e["join"], expansion=e["expansion"],
                         native_node=any(r["event"] == "routineUse" and r["node"] == e["node"] for r in events))
                    for e in events if e["event"] == "callToken" and e["name"] == "WORKER"]
        stock_hrb = location / f"{basename}-stock.hrb"
        stock = command(work / "tree/bin/linux/gcc/harbour", module, "-n2", "-w3", include, "-q0",
                        "-p", "-p+", "-gh", "-o" + str(stock_hrb), cwd=root)
        assert stock_hrb.read_bytes() == base[1].read_bytes()
        stock_diag = (stock[0] + stock[1]).decode("utf-8", "replace").splitlines()
        diagnostics = [line for line in stock_diag if "Warning W" in line]
        ppo = root / Path(module).with_suffix(".ppo")
        ppt = ppo.with_suffix(".ppt")
        # -p normally places these alongside the -o target, depending on compiler revision.
        if not ppo.exists():
            ppo = location / ppo.name
        if not ppt.exists():
            ppt = location / ppt.name
        preprocessed = [line for line in ppo.read_text().splitlines()
                        if any(marker in line.upper() for marker in ("IIF", "WORKER", "PUBLICUSE"))]
        pp_rules = [line for line in ppt.read_text().splitlines()
                    if any(marker in line.lower() for marker in ("concatenate", "joincall", "twice"))]
        for variant, result in zip(("tools", "p1", "observed"), (base, p1, extended)):
            paths[variant, case, module] = result[1]
        evidence[basename] = dict(parity=True, original_bytes=len(base[0]), p1_bytes=len(p1[0]),
                                  extended_bytes=len(extended[0]), observed=observed, ppo=preprocessed,
                                  ppt=pp_rules, warnings=diagnostics,
                                  hrb_sha256=query.sha(base[1].read_bytes()))
    # E1/P1 and Novo 2. Compare with independent source control with the branch removed,
    # keeping each source line in place. Assert that the compiler did not keep capture p-code.
    new_root = location / "new"
    source = new_root / "local.prg"
    original = source.read_bytes()
    folded = b'   OutStd( IIF( .T., "folded", Worker() ), "|" )'
    discarded = b'   OutStd( IIF( .T., 2, {|| Worker() + n } ), IIF( .T., "", JOINFN( Work, er ) ), "|" )'
    control = original.replace(folded, b'   OutStd( "folded", "|" )').replace(discarded, b'   OutStd( 2, "", "|" )')
    assert control != original and control.count(b"\n") == original.count(b"\n")
    source.write_bytes(control)
    _, reduced, (_, reduced_stderr) = inspect(work / "tools", new_root, source.name,
                                              ("-w3", "-n2", "-i" + str(work / "tree/include")), "reduced")
    source.write_bytes(original)
    assert reduced.read_bytes() == paths["tools", "new", source.name].read_bytes()
    assert b"W0032" in reduced_stderr
    raw = paths["tools", "new", source.name].read_bytes()
    symbols, functions = normalized(raw, b"", b"")
    evidence["removed_operands"] = dict(hrb_equal=True, functions=[name.decode() for name, _ in functions],
                                       symbol_count=len(symbols))
    for variant in ("tools", "p1", "observed"):
        for _ in range(9):
            timed(samples, variant, inspect, work / variant, new_root, source.name,
                  ("-w3", "-n2", "-i" + str(work / "tree/include")), f"timed-{variant}")
    outputs = {variant: command(loader, paths[variant, "new", "local.prg"],
                                paths[variant, "new", "public.prg"], cwd=new_root)[0].decode()
               for variant in ("tools", "p1", "observed")}
    assert len(set(outputs.values())) == 1 and {v.replace(" ", "") for v in outputs.values()} == {
        "folded|11|22|2|11Worker()"}, outputs
    evidence["runtime_exact_hrb"] = outputs
    evidence["per_module_probe"] = summarize(samples)
    demo = location / "demo"
    app = demo / "app.prg"
    original_app = app.read_bytes()
    reference = original_app.replace(b"RETURN IIF( .T., 1, Worker() )", b"RETURN 1")
    assert reference != original_app
    app.write_bytes(reference)
    _, reduced_app, _ = inspect(work / "tools", demo, "app.prg", ("-w3", "-n2", include), "demo-no-iif")
    assert reduced_app.read_bytes() == paths["tools", "demo", "app.prg"].read_bytes()
    app.write_bytes(original_app)
    base_exe = compile_exe(work, demo, "demo.hbp", "demo-baseline")
    app.write_bytes(original_app.replace(b"TWICE Worker", b"TWICE Spare"))
    new_exe = compile_exe(work, demo, "demo.hbp", "demo-updated")
    app.write_bytes(original_app)
    runtime = [command(exe, "Worker", cwd=demo)[0].decode() for exe in (base_exe, new_exe)]
    assert runtime == ["8|1|wwNIL NIL|ws|w", "8|1|ppNIL NIL|ws|w"], runtime
    evidence["demo_runtime"] = dict(removed_iif_hrb_equal=True, before=runtime[0], overlay=runtime[1])
    profile = location / "profile"
    hbp = profile / "variant.hbp"
    base_exe = compile_exe(work, profile, hbp.name, "profile-default")
    hbp.write_bytes(hbp.read_bytes() + b"-DOWN_WORKER\n")
    new_exe = compile_exe(work, profile, hbp.name, "profile-own-worker")
    profile_outputs = [command(exe, cwd=profile)[0].decode() for exe in (base_exe, new_exe)]
    assert profile_outputs == ["w", "s"], profile_outputs
    evidence["profile_runtime"] = dict(default=profile_outputs[0], own_worker=profile_outputs[1])
    return evidence


def dynamic_control(work, location):
    from project_symbols import Project
    from index_session import IndexSession
    import rename_transaction as transaction

    transaction.BIN = query.bins
    folder = location / "dynamic"
    project = folder / "dynamic.hbp"
    tools = work / "tools"
    profile = query.hp.discover(project)
    baseline = Project(work / "syntax", folder, profile.modules, ((),),
                       profile.includes, options=profile.options)
    report = baseline.find("dynamic.prg", "Worker")
    proposal = baseline.preview("dynamic.prg", "Worker", "NextWorker")
    assert report["incomplete"] is True and list(proposal) == ["dynamic.prg"]
    legacy = IndexSession(tools, project, location / "dynamic-session")
    legacy.refresh()
    legacy_plan = legacy.request(dict(op="preview", module="dynamic.prg", old="Worker", new="NextWorker"))
    assert legacy_plan["plan"]["status"] == "preview"
    before_manifest = transaction.manifest(folder)
    consumers = (folder / "consumers.txt").read_text().splitlines()

    def run(exe, names):
        return [command(exe, arg, cwd=folder)[0].decode().strip() for arg in names]

    names = ("Worker", "NextWorker")
    before_exe = compile_exe(work, folder, project.name, "dynamic-before")
    before = run(before_exe, names)
    before_closed = run(before_exe, consumers)
    rename = ("dynamic.prg", "Worker", "NextWorker")
    plan, *_ = transaction.validate(tools, project, *rename)
    transaction.execute(tools, project, plan["revision"], *rename)
    after_exe = compile_exe(work, folder, project.name, "dynamic-after")
    after = run(after_exe, names)
    after_closed = run(after_exe, ["NextWorker" if name.upper() == "WORKER" else name for name in consumers])
    transaction.execute(None, project, plan["revision"], undo=True)
    assert transaction.manifest(folder) == before_manifest
    undo_exe = compile_exe(work, folder, project.name, "dynamic-undo")
    undo = run(undo_exe, names)
    assert before == undo == ["42|42", "42|missing"]
    assert after == ["42|missing", "42|42"]
    assert before_closed == after_closed == ["42|42"] * len(consumers)
    return dict(names=names, before=before, after=after, undo=undo, closed_before=before_closed,
                closed_after=after_closed, diff=plan["diff"], project_preview_incomplete=report["incomplete"])


@dataclass(frozen=True)
class Expected:
    case: str
    file: str
    needle: str
    module: str
    target: str
    scope: str
    marker: str | None = None
    multiplicity: int = 1
    name: str = "WORKER"


ORACLE = (
    Expected("E1", "app.prg", "Worker", "app.prg", "service.prg", "public", "RETURN IIF"),
    Expected("E3a", "leaf.ch", "Worker", "app.prg", "service.prg", "public"),
    Expected("E3b", "leaf.ch", "Worker", "other.prg", "other.prg", "static"),
    Expected("E4", "app.prg", "Worker", "app.prg", "service.prg", "public", "TWICE", 2),
    Expected("E11default", "profile.ch", "Worker", "variant.prg", "service.prg", "public"),
    Expected("E11own", "profile.ch", "Worker", "variant.prg", "variant.prg", "static"),
    Expected("N1folded", "local.prg", "Worker", "local.prg", "local.prg", "static", '"folded"'),
    Expected("N1local", "local.prg", "Worker", "local.prg", "local.prg", "static", "OutStd( Worker()"),
    Expected("N1public", "public.prg", "Worker", "public.prg", "public.prg", "public", "RETURN Worker"),
    Expected("N2", "local.prg", "Worker", "local.prg", "local.prg", "static", "{||"),
    Expected("N3", "local.prg", "Work", "local.prg", "local.prg", "static", "JOINCALL"),
    Expected("N3dead", "local.prg", "Work", "local.prg", "local.prg", "static", "JOINFN"),
    Expected("E9direct", "dynamic.prg", "Worker", "dynamic.prg", "dynamic.prg", "public", "hb_ntos"),
)

JOBS = (
    ("demo", "demo.hbp", "default", ORACLE[:4]),
    ("profile", "variant.hbp", "default", ORACLE[4:5]),
    ("profile", "variant.hbp", "own-worker", ORACLE[5:6]),
    ("new", "new.hbp", "default", ORACLE[6:12]),
    ("dynamic", "dynamic.hbp", "default", ORACLE[12:]),
)


def tally(expected, values):
    counts = Counter(values)
    observed = len(values)
    return dict(expected=expected, found=observed, absent=max(0, expected - observed),
                extra=max(0, observed - expected), correct=counts["correct"],
                wrong=counts["wrong"], candidate=counts["candidate"],
                ambiguous=counts["ambiguous"], unresolved=counts["unresolved"])


def differential(work, sandbox):
    from disk_index import create, lookup
    from index_session import IndexSession
    from project_symbols import Project

    rows, samples, volume = [], {}, {}
    for case, project, profile_name, oracle in JOBS:
        flags = query.PROFILES[profile_name]
        root = sandbox / (case + "-" + profile_name)
        shutil.copytree(HERE / "cases" / case, root)
        path = root / project
        if flags:
            with path.open("a") as out:
                out.write(" ".join(flags) + "\n")
        legacy = IndexSession(work / "tools", path, sandbox / (root.name + "-session"))
        profile, _ = timed(samples, "A_session_prepare", legacy.refresh)
        index = timed(samples, "A_project_prepare", Project, work / "syntax", root, profile.modules,
                      (tuple(flag[2:] for flag in flags),), profile.includes,
                      options=tuple(opt for opt in profile.options if opt not in flags))
        sessions = {}
        for variant in ("B", "C"):
            sessions[variant] = query.Session(work, sandbox / (root.name + "-" + variant), variant)
        params = dict(id=1, op="open", project=f"cases/{case}/{project}", profile=profile_name)
        snapshots = {k: v.request(params)["snapshot"] for k, v in sessions.items()}
        for expected in oracle:
            source = (root / expected.file).read_bytes()
            coords = point(source, expected.file, expected.needle, expected.marker)
            old_rows = legacy.index[expected.name]
            values_a = []
            for row in old_rows:
                site = row["site"]
                if (row["role"] not in KINDS or row["module"] != expected.module or not site or
                        site[:3] != (expected.file, coords["line"], coords["byteColumn"] - 1)):
                    continue
                targets = row["targets"]
                values_a.append("ambiguous" if len(targets) > 1 else "unresolved" if not targets else
                                "correct" if targets[0] == (expected.target, expected.scope, expected.name) else "wrong")
            p_rows = []
            for (module, name), candidates in ((key, value) for key, value in index.refs.items() if len(key) == 2):
                for row in candidates:
                    site = row["source"]
                    if (name == expected.name and site and row["module"] == expected.module and
                            row["role"] in KINDS and (site["file"], site["line"], site["byteColumn"]) ==
                            (expected.file, coords["line"], coords["byteColumn"])):
                        p_rows.append("candidate" if module == expected.target else "wrong")
            record = dict(case=expected.case, oracle=asdict(expected),
                          A_session=tally(expected.multiplicity, values_a),
                          A_project=tally(expected.multiplicity, p_rows))
            for variant, session in sessions.items():
                found = session.request(dict(id=2, op="resolve", snapshot=snapshots[variant], **coords))
                matches = [r for r in found["occurrences"] if r["module"] == expected.module
                           and r["name"] == expected.name and r["role"] in KINDS]
                values = []
                for r in matches:
                    if "target" in r:
                        target = r["target"]
                        actual = (target["module"], target["scope"], target["name"])
                        values.append("correct" if actual == (expected.target, expected.scope, expected.name) else "wrong")
                    elif r["resolution"] in ("candidate", "ambiguous"):
                        values.append(r["resolution"])
                    else:
                        values.append("unresolved")
                record[variant] = tally(expected.multiplicity, values)
            rows.append(record)

        if case == "demo":
            public = "service.prg", "Worker"
            db = sandbox / "demo.sqlite"
            timed(samples, "A_sqlite_prepare", create, db, work / "syntax", root,
                  list(profile.modules), profile.includes)
            for _ in range(25):
                disk = timed(samples, "A_sqlite_warm", lookup, db, root, list(profile.modules),
                             *public, includes=profile.includes)
                old = timed(samples, "A_session_warm", legacy.request, dict(op="find", name="Worker",
                                                                           generation=legacy.generation))
                src = timed(samples, "A_project_warm", index.find, *public)
            volume = dict(sqlite_db_bytes=db.stat().st_size, sqlite_json_bytes=len(json.dumps(disk)),
                          session_json_bytes=len(json.dumps(old)), project_json_bytes=len(json.dumps(src)))
            assert disk["incomplete"] and any(r["source"] and r["source"]["line"] == 23 and
                                               r["source"]["file"] == "app.prg" for r in disk["references"])
    totals = {name: dict(Counter()) for name in ("A_session", "A_project", "B", "C")}
    for name in totals:
        total = Counter()
        for row in rows:
            total.update(row[name])
        totals[name] = dict(total)
        assert total["wrong"] == total["extra"] == 0, totals
    return dict(rows=rows, totals=totals, metrics=summarize(samples), volume=volume)


def identity_and_cost(work, scratch):
    samples, volume = {}, {}
    app = fixture("demo", "app.prg")
    leaf = fixture("demo", "leaf.ch")
    args = dict(id=1, op="open", project="cases/demo/demo.hbp")
    e10 = {}
    for variant in ("B", "C"):
        session = query.Session(work, scratch / variant, variant)
        cold = query.Session(work, scratch / variant, variant, cold=True)
        for _ in range(9):
            base = timed(samples, f"{variant}_prepare", session.request, args)["snapshot"]
            cold_base = cold.request(args)["snapshot"]
            for index in range(10):
                ref = timed(samples, f"{variant}_warm", session.request,
                            dict(id=2, op="references", snapshot=base, file="service.prg", name="Worker"))
            for kind, change in (
                ("prg", edit(app, "app.prg", "Worker", "Spare", "TWICE")),
                ("transitive_ch", edit(leaf, "leaf.ch", "Worker", "Spare")),
            ):
                request = dict(id=3, op="update", snapshot=base, changes=[change])
                result = timed(samples, f"{variant}_update_{kind}", session.request, request)
                clean = timed(samples, f"{variant}_cold_{kind}", cold.request, dict(request, snapshot=cold_base))
                assert snapshot_state(session.snapshots[result["snapshot"]]) == snapshot_state(cold.snapshots[clean["snapshot"]])
                for engine, key in ((session, result["snapshot"]), (cold, clean["snapshot"])):
                    engine.request(dict(id=4, op="release", snapshot=key))
            shifted = session.request(dict(id=5, op="update", snapshot=base, changes=[
                dict(file="app.prg", start=0, end=0, expected="",
                     text="PROCEDURE Independent()\n   LOCAL x := 0\n   RETURN\n\n")]))["snapshot"]
            ids = []
            for snapshot in (base, shifted):
                events = session.snapshots[snapshot].units["app.prg"].events
                declaration, = [row for row in events if row["event"] == "declaration" and row["name"] == "N"]
                capture, = [row for row in events if row["event"] == "binding" and row["name"] == "N" and row["captured"]]
                assert declaration["symbol"] == capture["symbol"]
                ids.append(dict(symbol=declaration["symbol"], capture_slot=capture["slot"]))
                session.request(dict(id=6, op="release", snapshot=snapshot))
            cold.request(dict(id=6, op="release", snapshot=cold_base))
            assert ids[0]["symbol"] != ids[1]["symbol"]
            e10[variant] = ids
            volume[variant] = len(json.dumps(ref))
    return dict(timings=summarize(samples), warm_response_bytes=volume, E10=e10)


def shell_controls(work, name, location):
    """Extra compiler/runtime steps after the directed source reads."""
    shell_bytes, calls = 0, 0

    def invoke(*args, cwd):
        nonlocal shell_bytes, calls
        out, err = command(*args, cwd=cwd)
        shell_bytes += len(out) + len(err)
        calls += 1
        return out

    tree = work / "tree/bin/linux/gcc"
    if name == "uses":
        root = location / "demo"
        for module in ("app", "other"):
            invoke(tree / "harbour", f"{module}.prg", "-n2", "-q0", "-p", "-p+", "-gh",
                   "-o" + str(root / f"{module}.hrb"), cwd=root)
            invoke("rg", "-ni", "Worker|TWICE|HEADER_TARGET", f"{module}.ppo", f"{module}.ppt", cwd=root)
    elif name == "profile":
        root = location / "profile"
        for label, flag, expected in (("default", "", b"w"), ("own", "-DOWN_WORKER", b"s")):
            args = (flag,) if flag else ()
            invoke(tree / "hbmk2", "variant.hbp", *args, "-q0", "-quiet", "-gtstd", f"-oprofile-{label}", cwd=root)
            assert invoke(root / f"profile-{label}", cwd=root) == expected
    elif name == "edit":
        original = location / "demo"
        edited = location / "demo-edit"
        invoke("cp", "-a", original, edited, cwd=location)
        invoke("sed", "-i", "s/TWICE Worker/TWICE Spare/", "app.prg", cwd=edited)
        for root, expected in ((original, b"ww"), (edited, b"pp")):
            invoke(tree / "hbmk2", "demo.hbp", "-q0", "-quiet", "-gtstd", "-odemo", cwd=root)
            assert invoke(root / "demo", "Worker", cwd=root).split(b"|")[2] == expected + b"NIL NIL"
    return dict(commands=calls, bytes=shell_bytes)


def live_memory(work):
    result = {}
    for variant in ("B", "C"):
        usage = {}
        with client(work, variant, metrics=usage) as (ask, _):
            ask("diagnostics", snapshot="missing", ok=False)
            base = ask("open", project="cases/demo/demo.hbp")["snapshot"]
            leaf = fixture("demo", "leaf.ch")
            child = ask("update", snapshot=base,
                        changes=[edit(leaf, "leaf.ch", "Worker", "Spare")])["snapshot"]
            ask("release", snapshot=child)
            ask("release", snapshot=base)
        result[variant] = dict(empty=usage["1"], one_snapshot=usage["2"],
                               two_snapshots=usage["3"], both_released=usage["5"])
    return result


def interaction(work, location):
    """Recorded shell task exercise. Timings include subprocess and wire I/O."""
    tasks = [
        ("uses", ["rg -ni -C 1 'worker|twice|header_target' cases/demo"],
         [("open", dict(project="cases/demo/demo.hbp")),
          ("references", dict(file="service.prg", name="Worker", detail=True)),
          ("references", dict(file="other.prg", name="Worker", detail=True))]),
        ("profile", ["rg -n 'PROFILE_TARGET|Worker|OWN_WORKER' cases/profile",
                     "cat cases/profile/variant.hbp"],
         [("open", dict(project="cases/profile/variant.hbp")),
          ("resolve", point(fixture("profile", "profile.ch"), "profile.ch", "Worker")),
          ("open", dict(project="cases/profile/variant.hbp", profile="own-worker")),
          ("resolve", point(fixture("profile", "profile.ch"), "profile.ch", "Worker"))]),
        ("edit", ["rg -n 'TWICE|PROCEDURE (Worker|Spare)' cases/demo",
                  "sed -n '7,9p' cases/demo/app.prg"],
         [("open", dict(project="cases/demo/demo.hbp")),
          ("update", dict(changes=[edit(fixture("demo", "app.prg"), "app.prg", "Worker", "Spare", "TWICE")])),
          ("resolve_old", point(fixture("demo", "app.prg"), "app.prg", "Worker", "TWICE")),
          ("resolve", point(fixture("demo", "app.prg"), "app.prg", "Worker", "TWICE"))]),
        ("public_name", ["rg -n 'Worker|hb_IsFunction|hb_ExecFromArray' cases/dynamic",
                         "sed -n '39,86p' ../../../tests/ast/rename_transaction.py"],
         [("open", dict(project="cases/dynamic/dynamic.hbp")),
          ("references", dict(file="dynamic.prg", name="Worker", detail=True)),
          ("resolve", point(fixture("dynamic", "dynamic.prg"), "dynamic.prg", "hb_ExecFromArray"))]),
    ]
    results = {}
    for i, (name, searches, calls) in enumerate(tasks):
        trial = {}

        def shell():
            start = perf_counter()
            size = sum(len(command("bash", "-c", shell_line, cwd=HERE)[0]) for shell_line in searches)
            reads_ms = round((perf_counter() - start) * 1000, 3)
            scratch = location / name
            shutil.copytree(HERE / "cases", scratch)
            compiled = shell_controls(work, name, scratch)
            return dict(commands=len(searches) + compiled["commands"], bytes=size + compiled["bytes"],
                        source_only=dict(commands=len(searches), bytes=size, wall_ms=reads_ms),
                        wall_ms=round((perf_counter() - start) * 1000, 3), transcript=searches)

        def jsonl():
            start = perf_counter()
            with client(work) as (ask, transcript):
                base = None
                current = None
                for op, fields in calls:
                    if op == "resolve_old":
                        fields = dict(fields, snapshot=base)
                        op = "resolve"
                    elif current and op != "open":
                        fields = dict(fields, snapshot=current)
                    out = ask(op, **fields)
                    if op in ("open", "update"):
                        current = out["snapshot"]
                        base = base or current
            return dict(requests=len(calls), bytes=sum(len(json.dumps(row["response"])) + 1 for row in transcript),
                        request_bytes=sum(len(json.dumps(row["request"])) + 1 for row in transcript),
                        wall_ms=round((perf_counter() - start) * 1000, 3))

        methods = (("shell", shell), ("jsonl", jsonl))
        for method, trial_fn in methods[::1 if i % 2 == 0 else -1]:
            trial[method] = trial_fn()
        results[name] = trial
    return results


def main(work, destination):
    with tempfile.TemporaryDirectory(prefix="spike03-measure-") as temp:
        root = Path(temp)
        controls = root / "controls"
        shutil.copytree(HERE / "cases", controls)
        environment = dict(platform=platform.platform(), python=platform.python_version(),
                           gcc=command("gcc", "--version", cwd=root)[0].decode().splitlines()[0],
                           bison=command("bison", "--version", cwd=root)[0].decode().splitlines()[0])
        output = dict(environment=environment, comparison=differential(work, root / "diff"),
                      native=native_control(work, controls), E9=dynamic_control(work, controls),
                      cost=identity_and_cost(work, root / "cost"), interaction=interaction(work, root / "skills"),
                      live_memory_KiB=live_memory(work),
                      memory_KiB=dict(python=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                                      children_max=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss))
    destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    print("Evidências diferenciais, E9, paridade nativa e medições OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main(query.configure(args.work), args.output)
