"""Independent project controls and observations over a real RTL slice."""
from collections import Counter
from contextlib import closing
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from time import perf_counter

from bridge import investigate
from build import LAB, ROOT, build
from live import canonical, milliseconds
from project import open_project, publish, query, update
from regression import regression, test_live
from transport import Rejected

CORE = ROOT / "src/rtl"
FIX = LAB / "fixtures"


def manifest(area, view, units, includes, mode=3, defines=()):
    path = area / (view + ".json")
    path.write_text(canonical(dict(project="test", view=view, units=[str(p) for p in units],
                                   defaults=dict(includes=list(map(str, includes)), mode=mode,
                                                 defines=list(defines)))))
    return path


def cli(area, *args, code=0):
    result = subprocess.run([sys.executable, "-B", LAB / "project.py", area, *map(str, args)],
                            capture_output=True, timeout=120)
    assert result.returncode == code, (result.stderr, result.stdout)
    return json.loads(result.stdout), len(result.stdout)


def fixture_controls(area):
    mutable = area / "project-fixture"
    mutable.mkdir()
    first = mutable / "first"
    second = mutable / "second"
    first.mkdir()
    second.mkdir()
    for name in ("one.prg", "two.prg", "duplicate.prg", "provider-a.c", "provider-b.c", "provider.h"):
        shutil.copyfile(FIX / name, mutable / name)
    header = second / "project.ch"
    shutil.copyfile(FIX / "project.ch", header)
    one, two, duplicate = (mutable / p for p in ("one.prg", "two.prg", "duplicate.prg"))
    fixture = manifest(area, "fixture", [one, two, duplicate], [first, second])
    initial = update(area, fixture)
    assert initial["counts"] == {"coletada": 3}, initial
    head = initial["snapshot"]

    def q(action, **kwargs):
        return query(area, "test", "fixture", action, **kwargs)

    def rows(action, **kwargs):
        return q(action, **kwargs)["rows"]

    functions = rows("functions", name="RepeatedStatic")
    assert len(functions) == 2 and all(f["visibility"] == "static" for f in functions)
    statics = rows("uses", name="RepeatedStatic")
    assert len(statics) == 2 and all(s["state"] == "local_compiler" and not s["candidates"]
                                     for s in statics)
    assert {f["id"]: f["module"] for f in functions} == {s["target"]: s["module"] for s in statics}
    assert {(r["kind"], r["site"][1], r["state"]) for r in rows("uses", name="ProjectTwo")} == {
        ("function_ref", 4, "external_candidate"), ("call", 6, "external_candidate")}
    assert len(rows("uses", name="ProjectOne")) == 1
    assert rows("uses", name="NoProvider")[0]["state"] == "external_unresolved"
    ambiguous, = rows("uses", name="AmbiguousProvider")
    assert ambiguous["state"] == "external_ambiguous" and len(ambiguous["candidates"]) == 2
    assert set(ambiguous["candidates"]) == {r["id"] for r in rows("functions", name="AmbiguousProvider")}
    assert rows("incoming", identity=ambiguous["candidates"][0]) == [ambiguous]
    assert {r["unit"] for r in rows("impact", unit=header)} == {str(one), str(two)}
    assert any(row["unit"] == str(one) and row["name"] == "PROJECTTWO"
               for row in rows("impact", unit=two) if row["reason"] == "public_symbol_candidate")
    page, _ = cli(area, "uses", "test", "fixture", "--name", "ProjectTwo", "--limit", 1)
    continuation, _ = cli(area, "uses", "test", "fixture", "--name", "ProjectTwo", "--offset", 1,
                          "--expect-snapshot", page["snapshot"], "--limit", 1)
    assert page["observed"] == 2 and page["returned"] == 1 and page["next_offset"] == 1
    assert continuation["next_offset"] is None and continuation["rows"][0]["kind"] == "call"
    assert update(area, fixture)["snapshot"] == head
    header.write_text(header.read_text() + "\n/* shared dependency edit */\n")
    assert q("uses", name="ProjectTwo")["state"] == "desatualizado"
    assert len(rows("uses", history=head, name="ProjectTwo")) == 2
    edited_ch = update(area, fixture)
    assert edited_ch["counts"] == {"coletada": 2, "reutilizada": 1}, edited_ch
    (first / "project.ch").write_text("#define PROJECT_BRANCH .F.\n")
    assert q("status")["state"] == "desatualizado"
    shadow = update(area, fixture)
    assert shadow["counts"] == {"coletada": 2, "reutilizada": 1}
    swapped = manifest(area, "fixture", [one, two, duplicate], [second, first], defines=["MARKER=1"])
    assert update(area, swapped)["counts"] == {"coletada": 3}
    original_two = two.read_text()
    two.write_text(original_two.replace("FUNCTION AmbiguousProvider()", "FUNCTION RevisedProvider()"))
    assert q("status")["state"] == "desatualizado"
    edit = update(area, swapped)
    assert edit["counts"] == {"coletada": 1, "reutilizada": 2}, edit
    assert rows("uses", name="AmbiguousProvider")[0]["state"] == "external_candidate"
    without = manifest(area, "fixture", [one, two], [second, first], defines=["MARKER=1"])
    removal = update(area, without)
    assert removal["counts"] == {"reutilizada": 2}
    assert rows("uses", name="AmbiguousProvider")[0]["state"] == "external_unresolved"
    with closing(open_project(area)) as db:
        older = db.execute("INSERT INTO project_run(project,view,manifest) VALUES('test','fixture','{}')").lastrowid
        db.execute("INSERT INTO project_run(project,view,manifest) VALUES('test','fixture','{}')")
        try:
            publish(db, older, "test", "fixture", [])
        except Rejected as exc:
            assert str(exc) == "atualização ultrapassada"
        else:
            raise AssertionError("atualização atrasada publicada")
    interrupted = manifest(area, "fixture", [one, duplicate], [second, first])
    result = subprocess.run([sys.executable, "-B", __file__, "--interrupt", area, interrupted],
                            check=False, timeout=120)
    assert result.returncode == 71
    assert q("status")["snapshot"] == removal["snapshot"]
    assert q("status")["state"] == "atual"
    two.write_text("FUNCTION ProjectTwo(\n")
    without = manifest(area, "fixture", [one, two], [second, first], defines=["MARKER=1"])
    refused = update(area, without)
    assert refused["counts"] == {"recusada": 1, "reutilizada": 1}
    assert q("uses", name="ProjectTwo")["diagnostics"][0]["state"] == "recusada"
    assert query(area, "test", "fixture", "uses", history=head, name="ProjectOne")["observed"] == 1

    return dict(initial=head, shared_header=edited_ch["update_ms"], shadow=shadow["update_ms"],
                declaration_edit=edit["update_ms"], removal=removal["update_ms"], mutable=mutable)


def bridge_controls(area, mutable):
    choice = FIX / "choice.prg"
    alert = CORE / "alert.prg"
    sources = [[mutable / "provider-a.c"], [mutable / "provider-b.c"]]
    profiles, examples, projection = {}, {}, {}
    for mode in (0, 3):
        view = f"bridge-gc{mode}"
        left, right = FIX / "cycle-left.prg", FIX / "cycle-right.prg"
        embedded = FIX / "embedded.prg"
        path = manifest(area, view, [choice, alert, left, right, embedded], [ROOT / "include"], mode)
        snapshot = update(area, path)["snapshot"]
        identity, primary = investigate(area, snapshot, choice, sources, reverse=True)
        alternate = primary["alternate"]
        data = query(area, "test", view, "uses", name="BridgeProbe", build=identity, details=True)
        reverse = query(area, "test", view, "uses", name="BridgeProbe", build=alternate, details=True)
        assert len(data["rows"]) == 2
        assert {r["kind"] for r in data["rows"]} == {"call", "function_ref"}
        for answer, provider in ((data, "provider-a.c"), (reverse, "provider-b.c")):
            for row in answer["rows"]:
                assert row["link"]["selection"]["provider_source"].endswith(provider)
                assert row["link"]["table_entry"]["relocation"]
                assert len(row["link"]["candidates"]) == 2
        old, new = query(area, "test", view, "builds", identity=identity, details=True)["rows"][0], \
                   query(area, "test", view, "builds", identity=alternate, details=True)["rows"][0]
        assert old["payload"]["objects"][0]["fingerprint"] == new["payload"]["objects"][0]["fingerprint"]
        assert bool(primary["objects"][0]["gc3_pushes"]) == (mode == 3)
        profiles[mode] = identity
        projection[f"choice{mode}"] = [data["rows"][0]["link"]["selection"]["provider_source"],
                                       reverse["rows"][0]["link"]["selection"]["provider_source"]]
        if mode == 3:
            cycle, mutual = investigate(area, snapshot, left, [], harbour=[right])
            opposite, _ = investigate(area, snapshot, right, [], harbour=[left])
            for name, cycle_identity in (("CycleRight", cycle), ("CycleLeft", opposite)):
                row, = query(area, "test", view, "uses", name=name, build=cycle_identity)["rows"]
                assert row["state"] == "external_candidate" and row["target"] is None
                claim = row["link"]["selection"]
                assert claim["language"] == "Harbour" and claim["provider_scope"], (name, claim)
                projection[name] = claim["language"]
            inline, _ = investigate(area, snapshot, embedded, [])
            answer, = query(area, "test", view, "uses", name="InlineProbe", build=inline)["rows"]
            assert answer["state"] == "local_native_entry"
            assert answer["link"]["object_destination"]["line"] == 6
            assert answer["link"]["object_destination"]["language"] == "C_embutido"
            projection["embedded"] = answer["link"]["object_destination"]["language"]
            started = perf_counter()
            alert_id, native = investigate(area, snapshot, alert,
                                            [[CORE / n for n in ("colorind.c", "gtfunc.c", "strrepl.c")]])
            selected = native["link"]["selected"]
            assert selected["HB_FUN_HB_COLORINDEX"]["provider_line"] == 49
            assert selected["HB_FUN_HB_GTALERT"]["provider_line"] == 114
            assert selected["hb_gtAlert"]["member"] == "gtapi.o"
            assert selected["HB_FUN_HB_STRREPLACE"]["provider_line"] == 54
            for name, lines in (("HB_COLORINDEX", [57, 130]), ("HB_GTALERT", [80, 153]),
                                ("HB_STRREPLACE", [58, 131])):
                answer = query(area, "test", view, "uses", name=name, build=alert_id, details=True)
                assert [r["site"][1] for r in answer["rows"]] == lines, (name, answer)
                assert all(r["link"]["selection"]["language"] == "C" for r in answer["rows"]), answer
                examples[name] = answer
                projection[name] = [lines, selected["HB_FUN_" + name]["provider_source"]]
            examples["alert_collection_ms"] = milliseconds(started)
            capture_answer, _ = cli(area, "capture", snapshot, "alert.o", "colorind.o", "gtfunc.o", "strrepl.o",
                                    "dirscan.o", "wait.o", "tgetlist.o", "menuto.o", "dbedit.o", "gtapi.o")
            captured = query(area, "test", view, "builds", identity=capture_answer["id"], details=True)["rows"][0]
            events = captured["payload"]["invocations"]
            assert {Path(row["argv"][0]).name for row in events} == {"harbour", "gcc"}
            assert all(row["status"] == 0 and row["origin"] == "build_real_capturado" for row in events)
            examples["captured_invocations"] = events
            examples["captured_products"] = captured["payload"]["products"]
            replay = area / "replay.json"
            replay.write_text(canonical(dict(project="test", view="make-replay",
                                             units=[dict(path=str(alert), capture=capture_answer["id"])])))
            replayed = update(area, replay)
            assert replayed["counts"] == {"coletada": 1}, replayed
            with closing(open_project(area)) as db:
                product = json.loads(db.execute(
                    "SELECT g.provenance FROM project_member m JOIN generation g ON g.id=m.generation "
                    "WHERE m.snapshot=?", (replayed["snapshot"],)).fetchone()[0])
            assert product["collection"]["products"]["alert.c"] == captured["payload"]["products"]["alert.c"]
            examples["make_replay_c_equal"] = True
            assert any(row.get("build") == identity for row in query(
                area, "test", view, "impact", unit=mutable / "provider.h")["rows"])
            (mutable / "provider.h").write_text("#define PROVIDER_VALUE 153\n")
            stale = query(area, "test", view, "uses", name="BridgeProbe", build=identity)
            assert stale["state"] == "atual" and all(r["link"]["state"] == "desatualizado" for r in stale["rows"])
            assert query(area, "test", view, "uses", history=snapshot, name="BridgeProbe",
                         build=identity)["rows"][0]["link"]["selection"]
            (mutable / "provider.h").write_text((FIX / "provider.h").read_text())
            assert query(area, "test", view, "uses", name="BridgeProbe", build=alternate)["rows"][0]["link"]["state"] == "atual"
            (mutable / "provider-b.c").write_text((mutable / "provider-b.c").read_text() + "\n")
            assert query(area, "test", view, "uses", name="BridgeProbe", build=alternate)["rows"][0]["link"]["state"] == "desatualizado"
            (mutable / "provider-b.c").write_text((FIX / "provider-b.c").read_text())
            for artifact in ("caller.o", "providers-0.a"):
                candidates = [Path(path) for path in old["fingerprints"] if Path(path).name == artifact]
                changed, = candidates
                original = changed.read_bytes()
                changed.write_bytes(original + b"modified")
                assert query(area, "test", view, "uses", name="BridgeProbe",
                             build=identity)["rows"][0]["link"]["state"] == "desatualizado"
                changed.write_bytes(original)
            examples["invalidation_controls"] = ["C_header", "C_source", "object", "library"]
    return projection, examples


def percentile(values, percentage):
    values = sorted(values)
    return values[max(0, (len(values) * percentage + 99) // 100 - 1)] if values else None


def scale(area):
    indexed = update(area, LAB / "scale.json")
    observed = []
    sizes = []
    for name in ("HB_COLORINDEX", "HB_GTALERT", "DBEDIT", "ALERT", "HB_DOSCAN", "HITTEST", "NO_SUCH_NAME") * 3:
        start = perf_counter()
        answer, size = cli(area, "uses", "core", "rtl-gc3", "--name", name, "--limit", 8)
        assert answer["state"] == "atual", answer
        observed.append(milliseconds(start))
        sizes.append(size)
    usage = query(area, "core", "rtl-gc3", "uses", limit=1)
    class_rows = query(area, "core", "rtl-gc3", "classes", name="SETTLE", unit=CORE / "tgetlist.prg",
                       details=True)["rows"]
    messages = query(area, "core", "rtl-gc3", "messages", name="SETTLE", unit=CORE / "tgetlist.prg")["rows"]
    assert any((row["site"] or {}).get("line") == 206 and row["dynamic_target"] is None for row in messages)
    assert any(row["kind"] == "method_registration_code" and row["implementation"] for row in class_rows)
    accepted = [row for row in indexed["units"] if row["result"] == "coletada"]
    return dict(index=indexed["counts"], update_ms=indexed["update_ms"],
                refusals=[row for row in indexed["units"] if row["result"] == "recusada"],
                facts=dict(sum_counts(accepted)), invocations=usage["observed"],
                transport_bytes=sum(row["stream_bytes"] for row in accepted),
                slowest_collection=[dict(unit=r["unit"], ms=r["collect_ms"])
                                    for r in sorted(accepted, key=lambda r: r["collect_ms"], reverse=True)[:5]],
                query_ms=dict(p50=percentile(observed, 50), p95=percentile(observed, 95), n=len(observed)),
                response_bytes=dict(p50=percentile(sizes, 50), p95=percentile(sizes, 95)),
                collect_ms={f"p{p}": percentile([r["collect_ms"] for r in accepted], p) for p in (50, 95)},
                import_ms={f"p{p}": percentile([r["import_ms"] for r in accepted], p) for p in (50, 95)},
                classes=class_rows, messages=messages)


def sum_counts(units):
    counts = Counter()
    for unit in units:
        counts.update(unit["counts"])
    return counts


def scenario(area):
    compiler = build(area / "build")
    report, regression_projection = regression(area, compiler)
    fixtures = fixture_controls(area)
    projection, examples = bridge_controls(area, fixtures.pop("mutable"))
    measurements = scale(area)
    with closing(open_project(area)) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        history = {name: db.execute(f"SELECT count(*) FROM {name}").fetchone()[0] for name in
                   ("generation", "project_snapshot", "project_member", "build_evidence")}
    evidence = dict(parity=report["results"]["paridade"], fixtures=fixtures, examples=examples,
                    scale=measurements, build=compiler, database_bytes=(area / "index.sqlite").stat().st_size,
                    history=history, python_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    child_peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    logical = dict(bridge=projection, inheritance=regression_projection, scale=measurements["index"],
                   facts=measurements["facts"], messages=[r["site"] for r in measurements["messages"]],
                   methods=len(measurements["classes"]))
    for name, data in (("evidence", evidence), ("projection", logical)):
        value = test_live.scrub(data, area)
        (area / f"{name}.json").write_text(json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "--interrupt":
        update(Path(sys.argv[2]), Path(sys.argv[3]), before_commit=lambda: os._exit(71))
    else:
        scenario(Path(sys.argv[1]))
