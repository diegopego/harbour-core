"""End-to-end tests using the installed hbci in independent processes."""
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from time import perf_counter

LAB = Path(__file__).resolve().parents[1]
CORE = LAB.parents[2]
V19 = LAB.parent / "19-project-intelligence"


def run(argv, cwd, code=0, timeout=240):
    result = subprocess.run(list(map(str, argv)), cwd=cwd, capture_output=True, timeout=timeout)
    assert result.returncode == code, (argv, code, result.returncode, result.stdout, result.stderr)
    return result


def scenario(area, full):
    prefix, state, fixture = (area / name for name in ("prefix", "state", "fixture"))
    fixture.mkdir()
    for source in (LAB / "tests/fixtures").iterdir():
        shutil.copyfile(source, fixture / source.name)
    (prefix / "bin").mkdir(parents=True)
    sentinel = prefix / "bin/untouched"
    sentinel.write_text("preservar")
    installer = [sys.executable, "-B", LAB / "install.py"]

    def install(action, *extra, code=0):
        result = run([*installer, action, "--prefix", prefix, *extra], area, code)
        return json.loads(result.stdout or result.stderr)

    started = perf_counter()
    info = install("install", "--compiler-source", CORE)
    installation_ms = round((perf_counter() - started) * 1000, 3)
    assert install("install", "--compiler-source", CORE)["reused"]
    assert install("check", "--compiler-source", fixture, code=1)["error"]
    executable = prefix / "bin/hbci"
    installed = executable.resolve().parent
    assert not any((installed / p).exists() for p in ("experiments", "test_project.py", "regression.py"))
    logs = []

    def cli(*args, root=fixture, profile=None, code=0, log=False):
        command = [executable, "--project", root, "--state-dir", state]
        if profile:
            command.extend(("--profile", profile))
        command.extend(args)
        started = perf_counter()
        result = run(command, area, code)
        output = result.stdout if code == 0 else result.stderr.splitlines()[-1]
        parsed = json.loads(output)
        if log:
            logs.append(dict(command=[str(a).replace(str(area), "$LAB_TMP").replace(str(CORE), "$CORE")
                                      for a in command], ms=round((perf_counter() - started) * 1000, 3),
                             bytes=len(output), state=parsed.get("state"), observed=parsed.get("observed"),
                             conclusions=[r.get("conclusion", r.get("kind")) for r in parsed.get("rows", [])]))
        return parsed

    assert cli("version")["release"] == info["release"]
    assert cli("doctor")["optional"]["gcc"]
    assert "references" in run([executable, "--help"], area).stdout.decode()
    cli("init", "--dir", ".")
    assert cli("status")["state"] == "unknown"
    first = cli("index", "--details")
    assert first["summary"]["accepted"] == 3, first
    first_id = first["snapshot"]
    assert cli("update")["summary"]["reused"] == 3
    related = cli("callers", "--name", "Beta", log=True)
    assert {r["kind"] for r in related["rows"]} == {"call", "function_ref"}, related
    assert all(r["conclusion"] == "external_candidate" for r in related["rows"]), related
    first_page = cli("callers", "--name", "Beta", "--limit", "1")
    assert first_page["observed"] == 2 and first_page["next_offset"] == 1
    assert cli("callers", "--name", "Beta", "--limit", "1", "--offset", "1",
               "--expect-snapshot", first_id)["rows"][0]["id"] != first_page["rows"][0]["id"]
    detail = cli("definition", "--at", "a.prg", 8, 7, log=True)
    assert detail["rows"][0]["site"][:3] == [str(fixture / "a.prg"), 4, 10], detail
    declaration = detail["rows"][0]["id"]
    refs = cli("references", "--id", declaration, log=True)
    assert {r["site"][1] for r in refs["rows"]} == {5, 8, 10}, refs
    assert {r["site"][1] for r in cli("captures", "--name", "NCOUNT", log=True)["rows"]} == {4}
    static = cli("definition", "--name", "LocalOnly", log=True)
    assert static["resolution"] == "ambiguous" and len(static["rows"]) == 2, static
    assert cli("definition", "--id", static["rows"][0]["id"])["observed"] == 1
    assert cli("dependencies", "--unit", "a.prg", log=True)["observed"] == 2
    assert cli("impact", "--unit", "shared.ch", log=True)["observed"] == 2
    assert cli("callees", "--name", "ALPHA", "--kind", "function_ref")["observed"] == 1
    deferred = cli("uses", "--name", "ReservedRuntime", log=True)
    assert deferred["rows"][0]["conclusion"] == "runtime_dependent", deferred
    local = cli("definition", "--at", "b.prg", 4, 8, log=True)
    assert local["rows"][0]["destination"]["site"][1] == 6, local
    assert cli("callers", "--name", "NEVERSEEN")["empty"]
    fixture_db, = state.glob("*/index.sqlite")
    (fixture / "shared.ch").write_text("#define STEP 3\n")
    assert cli("callers", "--name", "Beta", log=True)["state"] == "stale"
    refreshed = cli("update", "--details")
    assert (refreshed["summary"]["collected"], refreshed["summary"]["reused"]) == (2, 1), refreshed
    assert cli("references", "--id", declaration, "--snapshot", first_id, log=True)["state"] == "historical"
    assert cli("status")["state"] == "current"
    (fixture / "independent.prg").rename(fixture / "renamed.prg")
    assert cli("status")["state"] == "stale"
    assert cli("update")["summary"]["collected"] == 1
    (fixture / "bad.prg").write_text("FUNCTION Bad(\n")
    refused = cli("update")
    assert refused["summary"]["refused"] == 1
    assert cli("status", "--unit", "bad.prg", log=True)["rows"][0]["state"] == "refused"
    (fixture / "bad.prg").unlink()
    assert cli("update")["summary"]["refused"] == 0
    cli("init", "--dir", ".", "--mode", "0", profile="gc0")
    assert "ambíguos" in cli("status", code=3)["reason"]
    assert cli("index", profile="gc0")["summary"]["accepted"] == 3

    # A synthetic Git fixture permits HEAD changes without touching the work checkout.
    run(["git", "init", "-q", fixture], area)
    base = ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid"]
    run([*base, "add", "--", "*.prg", "shared.ch"], fixture)
    run([*base, "commit", "-qm", "fixture"], fixture)
    assert cli("status", profile="default")["state"] == "stale"
    assert cli("update", profile="default")["summary"]["reused"] == 3
    run([*base, "commit", "--allow-empty", "-qm", "head change"], fixture)
    assert cli("status", profile="default")["state"] == "stale"
    assert cli("update", profile="default")["summary"]["reused"] == 3

    # Force process exit inside the SQLite publication transaction.
    baseline = cli("status", profile="default")["snapshot"]
    (fixture / "b.prg").write_text((fixture / "b.prg").read_text() + "\n")
    script = """
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import project
from workspace import discover, read, recipes
area, root = map(Path, sys.argv[2:])
cfg = read(area, root)['profiles']['default']
discovery, units = discover(root, cfg)
configs, failures, _ = recipes(area, root, cfg, discovery, units)
project.update(area, str(root), 'default', configs,
               dict(discovery=discovery, compiler_release=__import__('workspace').release()['release']), failures,
               before_commit=lambda: os._exit(75))
"""
    run([sys.executable, "-B", "-c", script, installed, fixture_db.parent, fixture], area, 75)
    assert cli("status", profile="default")["snapshot"] == baseline
    command = [executable, "--project", fixture, "--state-dir", state, "--profile", "default", "update"]
    processes = [subprocess.Popen(command, cwd=area, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(2)]
    updates = []
    for process in processes:
        out, err = process.communicate(timeout=60)
        assert process.returncode == 0, err
        updates.append(json.loads(out))
    assert updates[0]["snapshot"] == updates[1]["snapshot"]
    assert cli("doctor", "--integrity")["database"]["integrity"] == ["ok"]
    assert cli("prune", "--keep", 1)["snapshots_removed"] > 0
    assert cli("status", "--snapshot", first_id, profile="default")["state"] == "unknown"
    with sqlite3.connect(fixture_db) as db:
        db.execute("PRAGMA user_version=190")
    assert "incompatível" in cli("status", profile="default", code=3)["reason"]
    assert cli("rebuild", "--replace-index", profile="default")["summary"]["coletada"] == 3
    fixture_db.write_bytes(b"broken sqlite fixture")
    assert cli("doctor", "--integrity", code=4)["error"] == "sqlite"
    cli("rebuild", "--replace-index", profile="default")
    assert cli("doctor", "--integrity")["database"]["foreign_keys"] == []

    scale = {}
    if full:
        historical = json.loads((V19 / "scale.json").read_text())
        old = [str((V19 / p).resolve().relative_to(CORE)) for p in historical["units"]]
        paths = [option for path in old for option in ("--file", path)]
        cli("init", "-I", "include", *paths, root=CORE, profile="m19")
        baseline = cli("index", "--details", root=CORE, profile="m19")
        assert baseline["summary"]["accepted"] == 62, baseline
        scale["m19"] = baseline["summary"] | dict(update_ms=baseline["update_ms"])
        scale["m19_timing"] = {Path(row["unit"]).name: {k: v for k, v in row.items()
                                if k.endswith("_ms") or k == "stream_bytes"}
                               for row in baseline["units"] if Path(row["unit"]).stem in
                               {"tbrowse", "tget", "listbox", "tgetlist", "tscalar"}}
        compact = cli("uses", "--name", "hb_ColorIndex", "--unit", "src/rtl/alert.prg",
                      root=CORE, profile="m19", log=True)
        detailed = cli("uses", "--name", "hb_ColorIndex", "--unit", "src/rtl/alert.prg",
                       "--details", root=CORE, profile="m19", log=True)
        assert compact["observed"] == detailed["observed"] == 2
        for scope in ("rtl", "core"):
            cli("init", "--make", scope, root=CORE, profile=scope)
            indexed = cli("index", "--details", root=CORE, profile=scope)
            assert indexed["summary"]["accepted"] >= (64 if scope == "rtl" else 90), indexed
            scale[scope] = indexed["summary"] | dict(update_ms=indexed["update_ms"],
                                                     invocations=indexed["capture_invocations"],
                                                     refusals=[(Path(x["unit"]).name, x["diagnostic"][:160])
                                                               for x in indexed["units"] if x["result"] == "recusada"])
        assert cli("messages", "--unit", "src/rtl/tgetlist.prg", "--name", "SETTLE", log=True,
                   root=CORE, profile="core")["observed"] >= 2
        assert cli("classes", "--unit", "src/rtl/tgetlist.prg", log=True, root=CORE,
                   profile="core")["observed"] > 0
        empty = area / "early"
        empty.mkdir()
        args = dict(root=CORE, profile="core")
        cli("observe-link", "--unit", "src/rtl/alert.prg", "--lib-dir", area / "missing", code=3, **args)
        evidence = cli("observe-link", "--unit", "src/rtl/alert.prg", "-I", empty,
                       "--archive", "src/rtl/colorind.c", "src/rtl/gtfunc.c", "src/rtl/strrepl.c", **args)
        assert evidence["link_status"] == 0 and evidence["selected"] >= 2, evidence
        for fn in ("hb_ColorIndex", "hb_gtAlert"):
            result = cli("uses", "--name", fn, "--unit", "src/rtl/alert.prg",
                         "--build", evidence["build"], log=True, **args)
            assert result["observed"] and all(row["conclusion"] == "implementation_c_proven"
                                              for row in result["rows"]), result
        shutil.copyfile(CORE / "include/hbapi.h", empty / "hbapi.h")
        later = cli("uses", "--name", "hb_ColorIndex", "--unit", "src/rtl/alert.prg",
                    "--build", evidence["build"], **args)
        assert later["state"] == "current" and later["build"]["state"] == "desatualizado", later
        old_result = cli("uses", "--name", "hb_ColorIndex", "--unit", "src/rtl/alert.prg",
                         "--snapshot", evidence["snapshot"], "--build", evidence["build"], **args)
        assert old_result["rows"][0]["conclusion"] == "implementation_c_proven"
        hbmk2 = CORE / "bin/linux/gcc/hbmk2"
        if hbmk2.is_file():
            plan = run([hbmk2, "-traceonly", "-run-", "-gtstd", fixture / "a.prg"], area)
            scale["hbmk2"] = dict(origin="planned", bytes=len(plan.stdout) + len(plan.stderr),
                                  stages=[stage for stage in ("Harbour compiler command",
                                          "C/C++ compiler command", "Linker command")
                                          if stage.encode() in plan.stdout + plan.stderr])
        assert cli("doctor", "--integrity", **args)["database"]["foreign_keys"] == []
        scale["database_bytes"] = next(p.stat().st_size for p in state.glob("*/index.sqlite")
                                      if p != fixture_db)

    assert install("uninstall")["removed"] and not executable.exists()
    assert sentinel.read_text() == "preservar" and fixture_db.is_file()
    assert not install("uninstall")["removed"]
    return dict(installation_ms=installation_ms, fixture_counts=first["summary"],
                scenarios=logs, scale=scale)


if __name__ == "__main__":
    area = Path(sys.argv[1]).resolve()
    print(json.dumps(scenario(area, "--full" in sys.argv[2:]), indent=2, ensure_ascii=False))
