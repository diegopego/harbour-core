"""Run E1–E11 and P1 against isolated A/B/C builds; see EXPERIMENTS.md."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import resource
import shutil
from statistics import median, quantiles
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent


def command(*args, cwd, ok=True):
    proc = subprocess.run(args, cwd=cwd, capture_output=True, timeout=60,
                          stdin=subprocess.DEVNULL)
    if ok is not None:
        assert (proc.returncode == 0) == ok, (args, proc.stdout, proc.stderr)
    return proc


def timing(samples):
    q1, _, q3 = quantiles(samples, method="inclusive") if len(samples) > 1 else samples * 3
    return dict(n=len(samples), median_ms=round(median(samples), 5),
                q1_ms=round(q1, 5), q3_ms=round(q3, 5))


def timed(samples, fn, *args, **kwargs):
    start = perf_counter()
    value = fn(*args, **kwargs)
    samples.append((perf_counter() - start) * 1000)
    return value


def cases(work, name, *files):
    path = work / name
    path.mkdir()
    for file in files:
        shutil.copyfile(HERE / "cases" / file, path / file)
    return path


def events(binpath, root, file, work, name, *flags, ok=True):
    log = work / (name + ".jsonl")
    hrb = work / (name + ".hrb")
    proc = command(binpath, log, file, *flags, "-q0", "-gh", "-o" + str(hrb),
                   cwd=root, ok=ok)
    rows = [json.loads(line) for line in log.read_bytes().splitlines()]
    assert rows[0] == {"version": 7, "event": "begin"}
    assert (rows[-1]["event"] == "commit") == ok
    diagnostics = (proc.stdout + proc.stderr).decode(errors="replace").strip()
    return rows, hrb, diagnostics


def calls(rows, name):
    return [row for row in rows if row[2:4] == ("call", name)]


def executable(binpath, root, project, stem, *arg):
    exe = root.parent / stem
    command(binpath / "hbmk2", project, "-gtstd", "-quiet", "-q0",
            "-o" + str(exe), cwd=root)
    return [command(exe, value, cwd=root).stdout.decode().strip() for value in arg]


def poc(tree, work, root, baseline):
    overlay = work / "overlay"
    overlay.mkdir()
    for dirname in ("src", "tests", "lib"):
        (overlay / dirname).symlink_to(tree / dirname, target_is_directory=True)
    shutil.copytree(tree / "include", overlay / "include")
    file = overlay / "include/hbexpra.c"
    original = file.read_text()
    needle = '      HB_TRACE( HB_TR_DEBUG, ( "hb_compExprNewFunCall(%s)", pName->value.asSymbol.name ) );'
    assert original.count(needle) == 1
    snippet = (HERE / "precall.inc").read_text().rstrip()
    file.write_text(original.replace(needle, snippet + "\n" + needle))
    out = work / "early"
    out.mkdir()
    command("sh", "tests/ast/build-probe.sh", out, "--hooks", cwd=overlay)
    recorded, hrb, diagnostics = events(out / "bindings", root, "app.prg", work, "early", "-w3")
    old_rows, old_hrb, old_diagnostics = baseline
    assert (hrb.read_bytes(), diagnostics) == (old_hrb.read_bytes(), old_diagnostics)
    early = [row for row in recorded if row["event"] == "earlyCall"]
    assert [row for row in recorded if row["event"] != "earlyCall"] == old_rows
    return dict(early=early, same_HRB=True, same_diagnostics=True, same_original_events=True)


def main(builds, work):
    from index_session import IndexSession
    from routine_preview import build, preview, scan
    from rename_transaction import execute, manifest, validate
    from disk_index import create, lookup

    tools = work / "tools"
    tools.mkdir()
    samples = {kind: [] for kind in ("observer", "initial", "analysis_cold", "prg", "ch", "find", "preview")}
    timed(samples["observer"], build, tools)
    probe = tools / "bindings"
    bins = {key: path / "bin/linux/gcc" for key, path in builds.items()}
    root = cases(work, "demo", "app.prg", "other.prg", "service.prg",
                 "bridge.ch", "leaf.ch", "demo.hbp")
    project = root / "demo.hbp"
    app = root / "app.prg"
    leaf = root / "leaf.ch"
    audit = dict()
    baseline = events(probe, root, "app.prg", work, "app", "-w3")
    rows, hrb, diagnostics = baseline
    app_source = {r["id"]: r for r in rows if r["event"] == "source"}
    n_decl, = [r for r in rows if r["event"] == "declaration" and r["name"] == "N"]
    captured, = [r for r in rows if r["event"] == "binding" and r["name"] == "N" and r["captured"]]
    assert n_decl["symbol"] == captured["symbol"] and captured["slot"] != 0
    audit["E2"] = dict(declaration=n_decl, capture=captured)
    audit["controls"] = {}
    for name, location in bins.items():
        control = work / (name + ".hrb")
        proc = command(location / "harbour", "app.prg", "-w3", "-q0", "-p", "-p+",
                       "-gh", "-o" + str(control), cwd=root)
        ppo = root / "app.ppo"
        ppt = root / "app.ppt"
        pp_files = {}
        for source in (ppo, ppt):
            if source.exists():
                pp_files[source.suffix] = source.read_text(errors="replace").splitlines()
                source.rename(work / (name + source.suffix))
        output = executable(location, root, project.name, "demo-" + name, "Worker", "Spare")
        assert output == ["8|1|wwNIL NIL|ws|w", "8|1|wwNIL NIL|ws|p"], output
        audit["controls"][name] = dict(same_HRB=hrb.read_bytes() == control.read_bytes(),
                                      diagnostics=(proc.stdout + proc.stderr).decode().strip(),
                                      output=output,
                                      ppo=[line for line in pp_files.get(".ppo", []) if "WORKER" in line.upper()],
                                      ppt=[line for line in pp_files.get(".ppt", []) if "TWICE" in line.upper()])
    assert audit["controls"]["C"]["same_HRB"]
    session = IndexSession(tools, project, work / "stage")
    timed(samples["initial"], session.refresh)
    lookup_rows = session.index["WORKER"]
    static_calls = [row for row in lookup_rows if row["role"] == "call"]
    duplicated = [row for row in static_calls if row["site"][0] == "app.prg"]
    assert len(duplicated) == 2 and duplicated[0] == duplicated[1], static_calls
    shared = [row for row in static_calls if row["site"][0] == "leaf.ch"]
    assert len(shared) == 2 and shared[0]["site"] == shared[1]["site"]
    assert {tuple(row["targets"][0]) for row in shared} == {
        ("service.prg", "public", "WORKER"), ("other.prg", "static", "WORKER")}
    plan = preview(tools, project, "service.prg", "Worker", "NextWorker")
    assert plan["status"] == "shared-origin", plan
    audit["E3"] = dict(shared=shared, preview=plan)
    expansions = [r for r in rows if r["event"] == "expand"]
    audit["E4"] = dict(calls=duplicated, observed_expansions=expansions)
    audit["E7"] = shared
    audit["E8"] = dict(runtime=audit["controls"]["C"]["output"], occurrences=lookup_rows)
    folded_line = next(i for i, line in enumerate(app.read_text().splitlines(), 1) if "IIF" in line)
    folded_origins = [s for s in app_source.values()
                      if s["file"].endswith("app.prg") and s["line"] == folded_line]
    assert not any(row["site"][0:2] == ("app.prg", folded_line) for row in static_calls)
    audit["E1"] = dict(line=folded_line, source_events=folded_origins, indexed_calls=duplicated)
    early = poc(builds["C"], work, root, baseline)
    folded_ids = {row["id"] for row in folded_origins if row["column"] == 23 and row["length"] == 6}
    assert len(folded_ids) == 1
    assert any(row["origin"] in folded_ids for row in early["early"]), early
    audit["P1"] = early

    base_text = app.read_text()
    base_leaf = leaf.read_text()
    audit["E6"] = []
    for i in range(12):
        if i % 2:
            app.write_text(base_text + f"// revision {i}\n")
            metric, expected = "prg", ["app.prg"]
        else:
            target = "Spare" if i % 4 == 0 else "Worker"
            leaf.write_text(base_leaf.replace("TARGET Worker", "TARGET " + target))
            metric, expected = "ch", ["app.prg", "other.prg"]
        profile, state = timed(samples[metric], session.refresh)
        assert session.cache.rebuilt == expected, session.cache.rebuilt
        # Independent compiler invocations, empty unit/link caches.
        assert state == timed(samples["analysis_cold"], scan, tools, session.folder, profile)
        audit["E6"].append(dict(edit=metric, rebuilt=expected, rebound=session.cache.rebound,
                                leaf_calls=[r for r in state[0] if r[2] == "call" and r[0]
                                            and r[0][0] == "leaf.ch"]))
    for _ in range(100):
        response = timed(samples["find"], session.request,
                         dict(op="find", generation=session.generation, name="Worker"))
        assert response["rows"] == session.index["WORKER"]

    dynamic = cases(work, "dynamic", "dynamic.hbp", "dynamic.prg")
    dynproject = dynamic / "dynamic.hbp"
    for i in range(8):
        cold = IndexSession(tools, project, work / f"cold-{i}")
        timed(samples["initial"], cold.refresh)
        trial = timed(samples["preview"], preview, tools, dynproject,
                      "dynamic.prg", "Worker", "NextWorker")
        assert trial["status"] == "preview", trial
    before = executable(bins["C"], dynamic, dynproject.name, "dynamic-before", "Worker")
    original_manifest = manifest(dynamic)
    rename = ("dynamic.prg", "Worker", "NextWorker")
    validated, *_ = validate(tools, dynproject, *rename)
    revision = validated["revision"]
    execute(tools, dynproject, revision, *rename)
    after = executable(bins["C"], dynamic, dynproject.name, "dynamic-after", "Worker")
    assert (before, after) == (["42|42"], ["42|missing"]), (before, after)
    execute(None, dynproject, revision, undo=True)
    assert manifest(dynamic) == original_manifest
    restored = executable(bins["C"], dynamic, dynproject.name, "dynamic-undo", "Worker")
    assert restored == before
    audit["E9"] = dict(runtime_before=before, runtime_after=after, runtime_undo=restored,
                      preview=trial, validation_diff=validated["diff"])

    initial_file = app.read_text()
    app.write_text(initial_file.replace("PROCEDURE Main( cTarget )",
                                        "PROCEDURE Independent()\n   LOCAL x := 0\n   RETURN\n\n"
                                        "PROCEDURE Main( cTarget )"))
    shifted, _, _ = events(probe, root, "app.prg", work, "shifted")
    shifted_decl, = [r for r in shifted if r["event"] == "declaration" and r["name"] == "N"]
    shifted_capture, = [r for r in shifted if r["event"] == "binding" and
                        r["name"] == "N" and r["captured"]]
    assert shifted_decl["symbol"] != n_decl["symbol"]
    assert shifted_decl["symbol"] == shifted_capture["symbol"]
    audit["E10"] = dict(before=n_decl, after=shifted_decl, capture_after=shifted_capture)
    app.write_text(initial_file)

    variant = cases(work, "variant", "variant.hbp", "variant.prg", "profile.ch", "service.prg")
    vp = variant / "variant.hbp"
    profile_session = IndexSession(tools, vp, work / "profiles")
    _, state_a = profile_session.refresh()
    vp.write_text(vp.read_text() + "-DOWN_WORKER\n")
    profile, state_b = profile_session.refresh()
    assert state_b == scan(tools, profile_session.folder, profile)
    use_a, = calls(state_a[0], "WORKER")
    use_b, = calls(state_b[0], "WORKER")
    assert use_a[0] == use_b[0] and use_a[-1] != use_b[-1]
    audit["E11"] = dict(public=use_a, static=use_b, rebuilt=profile_session.cache.rebuilt)

    edit = cases(work, "edit", "edit.hbp", "edit.prg")
    es = IndexSession(tools, edit / "edit.hbp", work / "edit-session")
    es.refresh()
    editable = edit / "edit.prg"
    valid = editable.read_text()
    invalid = {
        "function": valid.replace("PROCEDURE Editing()", "FUNCTION Editing("),
        "if": valid.replace('   OutStd( "draft" )', '   IF .T.\n      OutStd( "draft" )'),
        "paren": valid.replace('OutStd( "draft" )', 'OutStd( "draft"'),
        "argument": valid.replace('OutStd( "draft" )', 'OutStd( "draft", + )'),
        "include": '#include "absent.ch"\n' + valid,
        "macro": '#define SAMPLE( arg\n' + valid,
        "class": '#include "hbclass.ch"\n' + valid.replace("PROCEDURE Editing()", "CREATE CLASS Editing"),
    }
    audit["E5"] = {}
    include = "-i" + str(builds["C"] / "include")
    for name, text in invalid.items():
        editable.write_text(text)
        attempt = command(probe, work / f"candidate-{name}.jsonl", "edit.prg", include, "-q0", "-s",
                          cwd=edit, ok=None)
        if not attempt.returncode:
            audit["E5"][name] = dict(accepted=True)
            continue
        partial, _, diag = events(probe, edit, "edit.prg", work, "edit-" + name, include, ok=False)
        generation = es.generation
        original_cache = es.cache
        try:
            es.refresh()
        except ValueError:
            assert es.cache is original_cache and not es.ready and es.generation == generation
        else:
            raise AssertionError("invalid refresh published")
        try:
            es.request(dict(op="find", generation=generation, name="BeforeEdit"))
        except ValueError as error:
            blocked = str(error)
        else:
            raise AssertionError("stale generation became queryable")
        audit["E5"][name] = dict(accepted=False, events=dict(Counter(r["event"] for r in partial)),
                                 partial_routines=[r["name"] for r in partial if r["event"] == "routine"],
                                 diagnostics=[line.replace(str(edit), "<fixture>") for line in diag.splitlines()
                                              if "Error " in line],
                                 previous_generation=blocked)
    editable.write_text(valid)
    profile, recovered = es.refresh()
    assert recovered == scan(tools, es.folder, profile)

    matrix = cases(work, "ppmatrix", "ppmatrix.prg")
    audit["E12"] = {}
    for name, location in bins.items():
        command(location / "harbour", "ppmatrix.prg", "-q0", "-p", "-p+", "-gh",
                "-o" + str(work / (name + "-ppmatrix.hrb")), cwd=matrix)
        ppo = (matrix / "ppmatrix.ppo").read_text().splitlines()
        ppt = (matrix / "ppmatrix.ppt").read_text().splitlines()
        (matrix / "ppmatrix.ppo").rename(work / (name + "-matrix.ppo"))
        (matrix / "ppmatrix.ppt").rename(work / (name + "-matrix.ppt"))
        assert any("OutStd( 2 + 2 )" in line for line in ppo), ppo
        assert any("OutStd( 3 )" in line for line in ppo), ppo
        assert any("EXAC( 5 )" in line for line in ppo), ppo
        assert any('OutStd( 4, "EXAC", EXAC )' in line for line in ppo), ppo
        audit["E12"][name] = dict(ppo=ppo, ppt=ppt)
    matrix_rows, _, _ = events(probe, matrix, "ppmatrix.prg", work, "matrix-stream")
    audit["E12"]["expand"] = [r for r in matrix_rows if r["event"] == "expand"]

    db = work / "project.sqlite"
    disk_work = work / "disk-tools"
    disk_work.mkdir()
    from project_symbols import build as build_symbols
    build_symbols(disk_work)
    disk_modules = ["app.prg", "other.prg", "service.prg"]
    create(db, disk_work, root, disk_modules)
    start = perf_counter()
    disk_rows = lookup(db, root, disk_modules, "service.prg", "Worker")
    assert any(r["source"]["line"] == folded_line and r["module"] == "app.prg"
               for r in disk_rows["references"]) and disk_rows["incomplete"]
    audit["metrics"] = {key: timing(value) for key, value in samples.items()}
    audit["metrics"].update(
        python_peak_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        cached_stream_bytes=sum(len(unit.data) + len(unit.public) for unit in session.cache.units.values()),
        sqlite_bytes=db.stat().st_size, sqlite_rows=disk_rows,
        sqlite_lookup_with_validation_ms=round((perf_counter() - start) * 1000, 4))
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("A", "B", "C", "work", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    builds = {name: getattr(args, name).resolve(strict=True) for name in "ABC"}
    sys.path.insert(0, str(builds["C"] / "tests/ast"))
    os.environ["HB_AST_PARSER_DIR"] = str(builds["C"] / "src/compiler/obj/linux/gcc")
    work = args.work.resolve()
    work.mkdir()
    data = main(builds, work)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
