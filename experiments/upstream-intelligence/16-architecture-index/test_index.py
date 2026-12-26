"""Gabarito independente das implementações de importação e consulta."""
import copy
import json
from pathlib import Path
import platform
import sqlite3
import subprocess
import sys
from time import perf_counter

from adapters import NativeC, import_sample, ingest_case, publication
from queries import activate, context, freshness, original, query, scenario
from storage import LAB, Writer, canonical, connect, digest, document, seal

ALERT = "src/rtl/alert.prg"
DBEDIT = "src/rtl/dbedit.prg"
GETLIST = "src/rtl/tgetlist.prg"
WRAPPER = "HB_FUN_HB_GTALERT"
BRIDGE = "HB_FUN_BRIDGEPROBE"
SAMPLE = json.loads((LAB / "sample.json").read_text())


def lookup(db, unit, series, mode, profile="original", **kwargs):
    return query(db, unit, profile, series, mode, **kwargs)["matches"][0]


def at(db, unit, series, line, column=None, **kwargs):
    return lookup(db, unit, series, "at", line=line, column=column, **kwargs)


def first(records, kind):
    return next(r for r in records if r["kind"] == kind)


def lines(record):
    return [origin["line"] for origin in record["origin"]]


def oracle(db):
    static = lookup(db, ALERT, 11, "uses", name="s_lNoAlert")["matches"]
    uses = [(lines(use)[0], use["access"], use["edges"]["proprietário"][0]["name"]) for use in static]
    assert uses == [(37, "R", "ALERT"), (38, "W", "ALERT"), (41, "R", "ALERT"),
                    (95, "R", "HB_ALERT"), (96, "W", "HB_ALERT"), (99, "R", "HB_ALERT"),
                    (159, "W", "__NONOALERT")]
    assert all(lines(use["edges"]["declaração"][0]) == [25] for use in static)
    inactive = at(db, ALERT, 11, 25, profile="sem-undoc")
    assert inactive["status"] == "inativo sob perfil comprovado"
    access = {}
    for profile in ("original", "sem-undoc"):
        row = at(db, ALERT, 11, 113, profile=profile)
        access[profile] = [(r["origin"][0]["start"], r["access"]) for r in row["matches"]
                           if r["kind"] == "variável" and r["name"] in ("CMESSAGE", "CSTRING")]
        assert access[profile] == [(2717, "RW"), (2734, "?"), (2786, "R")]
        gap = next(r for r in row["matches"] if r.get("access") == "?")
        assert gap["proof"] == "confirmado" and gap["access_gap"]

    captures = {}
    for column, name, category, line, relation in ((45, "NRECS", "BLOCK_PARAMETER", 97, "parameter"),
                                                   (52, "LAPPEND", "LOCAL", 67, "capture")):
        use = first(at(db, DBEDIT, 12, 97, column)["matches"], "variável")
        target = use["edges"]["declaração"][0]
        resolved = use["edges"]["resolução"][0]
        assert use["name"] == name and target["category"] == category and lines(target) == [line]
        assert use["relation"] == relation and lines(use["edges"]["bloco"][0]) == [97]
        descriptor = resolved["edges"].get("descritor", [])
        assert bool(descriptor) == (relation == "capture")
        captures[name] = dict(relation=relation, category=category, declaration=line,
                              descriptor_slot=descriptor[0]["slot"] if descriptor else None)
    assert captures["LAPPEND"]["descriptor_slot"] == -1
    skipped = first(at(db, DBEDIT, 13, 97, 36)["matches"], "chamada")
    assert skipped["name"] == "SKIPPED" and lines(skipped["edges"]["declaração"][0]) == [367]
    assert skipped["edges"]["proprietário"][0]["name"] == "DBEDIT"
    assert lines(skipped["edges"]["bloco"][0]) == [97]
    direct = []
    for line, column, kind in ((2, 25, "referência"), (3, 19, "chamada")):
        row = first(at(db, "direct.prg", 13, line, column)["matches"], kind)
        assert row["name"] == "TARGET" and lines(row["edges"]["declaração"][0]) == [10]
        direct.append([line, kind])
    assert at(db, "invalid.prg", 13, 1)["status"] == "inválido"

    message_orders = {}
    for profile in ("original", "sem-c53"):
        messages = [m for m in at(db, GETLIST, 14, 206, profile=profile)["matches"] if m["kind"] == "envio"]
        physical = [(m["name"], m["origin"][0]["column"]) for m in messages]
        emitted = [(m["name"], m["count"]) for m in sorted(messages, key=lambda m: m["order"])]
        assert physical == [("_NPOS", 9), ("SETTLE", 19), ("NPOS", 29)]
        assert emitted == [("NPOS", 0), ("SETTLE", 1), ("_NPOS", 1)]
        assert all(m["dynamic_target"] is None and m["opcode"] == "HB_P_SENDSHORT" for m in messages)
        installation = lookup(db, GETLIST, 14, "method", profile=profile, name="Settle")["matches"]
        assert len(installation) == 1 and installation[0]["proof"] == "confirmado"
        impl = installation[0]["edges"]["implementação"][0]
        fragments = [(r["path"], r["line"], r["start"], r["end"]) for r in impl["origin"]]
        assert impl["name"] == "HBGETLIST_SETTLE"
        assert fragments == [(GETLIST, 71, 2652, 2661), ("include/hbclass.ch", 128, 5563, 5564),
                             (GETLIST, 82, 2865, 2871)]
        message_orders[profile] = dict(physical=physical, emitted=emitted, fragments=fragments)
    assert any(x["kind"] == "envio" for x in at(db, GETLIST, 14, 163)["matches"])
    assert not any(x["kind"] == "envio" for x in at(db, GETLIST, 14, 163, profile="sem-c53")["matches"])
    assert any(x["kind"] == "envio" for x in at(db, GETLIST, 14, 184, profile="sem-c53")["matches"])

    c_uses = {}
    for name, expected, member, slot in ((WRAPPER, [80, 153], "gtfunc.o", 13),
                                           ("HB_FUN_HB_COLORINDEX", [57, 130], "colorind.o", 5)):
        rows = lookup(db, ALERT, 15, "bridge", name=name, build="alert")["matches"]
        assert len(rows) == 1
        row = rows[0]
        assert row["slot"] == slot and [lines(r)[0] for r in row["uses"]] == expected
        selection = row["selection"]
        assert selection["status"] == "confirmado" and selection["execution"] is None
        assert selection["link"]["member"] == member
        found = selection["provider"]
        assert found["macro"] == "HB_FUNC"
        raw = original(db, 15, found["evidence"]["pointer"])["record"]
        assert raw["symbol"]["name"] == name and raw["object_sha256"] == selection["link"]["object_sha256"]
        if name == WRAPPER:
            internal = next(c for c in found["edges"]["chamada interna"] if c["name"] == "hb_gtAlert")
            assert lines(internal) == [116]
            assert any(r["symbol"] == "hb_gtAlert" and r["evidence"]["member"] == "gtapi.o"
                       for r in selection["internal_links"])
        c_uses[name] = dict(lines=expected, slot=slot, member=member, definition=found["origin"][0]["path"],
                            line=lines(found)[0], pointer=found["evidence"]["pointer"])
    return dict(static=uses, inactive=inactive["status"], access=access, captures=captures,
                skipped=dict(site=[97, 36], declaration=367, owner="DBEDIT"),
                direct=direct, messages=message_orders, wrappers=c_uses)


def bridge(db, build=None, view="historical"):
    return lookup(db, "bridge.prg", 15, "bridge", name=BRIDGE, build=build, view=view)["matches"][0]


def invalidation(db):
    all_cases = context(db)
    baseline = freshness(db, all_cases, {})
    already_stale = {(r["series"], r["unit"], r["profile"]) for r in baseline["collections"]
                     if r["state"] == "desatualizado"}
    assert len(already_stale) == 1 and next(iter(already_stale))[2] == "editado"

    def check(overlay, harbour, objects, build):
        status = freshness(db, all_cases, overlay)
        actual_hb = {(r["series"], r["unit"], r["profile"]) for r in status["collections"]
                     if r["state"] == "desatualizado"} - already_stale
        actual_objects = {key for key, reasons in status["objects"].items() if reasons}
        actual_builds = {b["build"] for b in status["builds"] if b["state"] == "desatualizado"}
        assert (actual_hb, actual_objects, actual_builds) == (harbour, objects, build), status
        return dict(harbour=sorted(actual_hb), objects=sorted(actual_objects), builds=sorted(actual_builds))

    stale = "0" * 64
    alerts = {(11, ALERT, p) for p in ("original", "sem-undoc")} | {(15, ALERT, "original")}
    shared = alerts | {(12, DBEDIT, "original"), (13, DBEDIT, "original")} | {
        (14, GETLIST, p) for p in ("original", "sem-c53")}
    output = dict(
        prg=check({"bytes": {ALERT: stale}}, alerts, {"alert.o"}, {"alert"}),
        shared_ch=check({"bytes": {"include/inkey.ch": stale}}, shared, {"alert.o", "gtfunc.o"}, {"alert"}),
        define=check({"profiles": {ALERT: {"argv": ["-dNEW"]}}}, alerts, {"alert.o"}, {"alert"}),
        include_order=check({"profiles": {ALERT: {"argv": ["-iB", "-iA"]}}}, alerts, {"alert.o"}, {"alert"}),
        c=check({"bytes": {"src/rtl/gtfunc.c": stale}}, set(), {"gtfunc.o"}, {"alert"}),
        header=check({"bytes": {"include/hbdefs.h": stale}}, set(), {
            "alert.o", "bridge.o", "colorind.o", "deferred.o", "driver.o", "gtfunc.o", "local.o",
            "provider-a.o", "provider-b.o"}, {"a", "adiada", "alert", "b"}),
        link=check({"changed_links": ["a"]}, set(), set(), {"a"}))
    with db:
        activate(db, "alert", {"bytes": {ALERT: stale}})
    assert at(db, ALERT, 11, 113, view="compatible")["status"] == "desatualizado"
    assert at(db, ALERT, 11, 113)["status"] == "observado"
    assert at(db, DBEDIT, 12, 97, 45, view="compatible")["status"] == "observado"
    assert at(db, DBEDIT, 12, 97, 45, view="current")["status"] == "manifesto incompleto"
    return output


def synthetic(path):
    db = connect(path, True)
    with db:
        raw = b"PRG C-region"
        sha = digest(raw)
        evidence = db.execute("INSERT INTO evidence(series,path,schema_version,sha256,metadata) VALUES(16,?,1,?,'{}')",
                              ("synthetic:test", sha)).lastrowid
        doc = document(db, "virtual:test", None, dict(sha256=sha, bytes=len(raw)), "teste")
        db.executemany("INSERT INTO region VALUES(?,?,?,?,?)",
                       [(doc, sha, 0, 4, "harbour"), (doc, sha, 4, 12, "c")])
        for i in (1, 2):
            db.execute("INSERT INTO unit VALUES(?,?,?,'harbour')", (i, f"virtual:{i}", doc))
        for run, uid, define in ((1, 1, True), (2, 1, False), (3, 2, False)):
            db.execute("INSERT INTO profile VALUES(?,?,?,?)", (run, uid, "teste", canonical(dict(define=define))))
            db.execute("INSERT INTO collection VALUES(?,?,?,?,?,?,1,1,'{}')",
                       (run, evidence, f"/{run}", uid, run, sha))
            db.execute("INSERT INTO dependency VALUES(?,?,?,'entrada em memória')", (run, doc, sha))
            writer = Writer(db, evidence, run)
            writer.fact("símbolo", 1, f"/{run}/symbols/0", {}, "S")
        edited = b"PRG C-edited"
        meta = dict(sha256=digest(edited), bytes=len(edited))
        assert document(db, "virtual:test", None, meta) == doc
        db.execute("INSERT INTO collection VALUES(4,?,?,1,1,?,1,1,'{}')", (evidence, "/4", meta["sha256"]))
        db.execute("INSERT INTO dependency VALUES(?,?,?,'entrada em memória')", (4, doc, meta["sha256"]))
        Writer(db, evidence, 4).fact("símbolo", 1, "/4/symbols/0", {}, "S")
        assert db.execute("SELECT count(DISTINCT collection) FROM fact").fetchone()[0] == 4
        assert db.execute("SELECT path FROM document").fetchone()[0] is None
        assert db.execute("SELECT count(*) FROM region").fetchone()[0] == 2
        try:
            db.execute("INSERT INTO edge VALUES(1,'inválida',0,2)")
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError("junção entre duas coletas sintéticas")
    db.close()


def rejects(call, exception=ValueError):
    try:
        call()
    except exception:
        return
    raise AssertionError("entrada inválida foi aceita")


def control_validity(db, directory):
    wrong = query(db, ALERT, "original", 11, "at", line=113, revision="0" * 64)
    assert wrong["status"] == "revisão errada"
    assert query(db, ALERT, "missing", 11, "at", line=113)["status"] == "fora_de_cobertura"
    assert at(db, ALERT, 11, 10000)["status"] == "sem observações no recorte"
    data = publication("13-function-references")[-1]
    source = next(c for c in data["cases"] if c["unit"] == DBEDIT)
    evidence = db.execute("SELECT id FROM evidence WHERE series=13").fetchone()[0]
    incomplete = copy.deepcopy(source)
    del incomplete["files"][DBEDIT]
    rejects(lambda: ingest_case(db, evidence, 13, "13-function-references", 999, incomplete))
    removed = copy.deepcopy(source)
    removed["uses"].pop()
    rejects(lambda: ingest_case(db, evidence, 13, "13-function-references", 999, removed))
    dangling = copy.deepcopy(source)
    dangling["uses"][0]["declaration"] = 9999
    dangling["integrity"] = seal({k: v for k, v in dangling.items() if k != "integrity"})
    db.execute("SAVEPOINT negative")
    rejects(lambda: ingest_case(db, evidence, 13, "13-function-references", 999, dangling))
    db.execute("ROLLBACK TO negative")
    db.execute("RELEASE negative")
    # Retirar o mapa elimina a seleção mesmo com referência e candidato intactos.
    published = publication("15-harbour-c")[-1]
    native = NativeC.__new__(NativeC)
    native.data = published
    case = next(c for c in published["cases"] if c["unit"] == ALERT)
    entry = next(r for r in case["generated"]["rows"] if r["c_symbol"] == WRAPPER)
    definition = next(r for r in published["definitions"] if r["symbol"]["name"] == WRAPPER)
    link = published["links"]["alert"]
    assert native.provider(case, entry, link, [(0, definition)]) == (0, None)
    assert native.provider(case, entry, dict(link, map_present=False), [(0, definition)])[0] is None
    corrupt = directory / "damaged.sqlite"
    corrupt.write_bytes(b"header invalidado")
    rejects(lambda: connect(corrupt), sqlite3.DatabaseError)
    assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    assert not list(db.execute("PRAGMA foreign_key_check"))


def control_build(db, path):
    for build, provider in (("a", "provider-a.o"), ("b", "provider-b.o")):
        row = bridge(db, build)
        assert len(row["uses"]) == 3
        assert sorted(x["kind"] for x in row["uses"]) == ["chamada", "chamada", "referência"]
        assert row["selection"]["link"]["member"] == provider
    assert len(bridge(db)["edges"]["candidato"]) == 2
    assert bridge(db)["selection"]["status"] == "desconhecido"
    assert bridge(db, "ausente")["selection"]["status"] == "desconhecido"
    # Controle reservado. O homônimo interno não pode herdar seleção nem candidatos externos.
    local = first(at(db, "local.prg", 15, 2, 11)["matches"], "chamada")
    assert lines(local["edges"]["declaração"][0]) == [4]
    local_entry = lookup(db, "local.prg", 15, "bridge", name=BRIDGE, build="a")["matches"][0]
    assert "candidato" not in local_entry["edges"] and local_entry["selection"]["status"] == "desconhecido"
    with db:
        activate(db, "a", {})
    a = bridge(db, "@active")["selection"]
    assert a["link"]["member"] == "provider-a.o"
    interrupted = subprocess.run([sys.executable, "-B", __file__, str(path), "--interrupt"], check=False)
    assert interrupted.returncode == 75
    assert scenario(db) == ("a", {})
    start = perf_counter()
    with db:
        activate(db, "b", {})
    elapsed = (perf_counter() - start) * 1000
    reopened = connect(path)
    try:
        b = bridge(reopened, "@active")["selection"]
        assert b["link"]["member"] == "provider-b.o"
        assert a["execution"]["stdout"] == "151/151/S/909\n"
        assert b["execution"]["stdout"] == "252/252/S/909\n"
        assert bridge(reopened, "a")["selection"] == a
        assert bridge(reopened)["selection"]["status"] == "desconhecido"
    finally:
        reopened.close()
    return dict(before="provider-a.o", after="provider-b.o", without_build="desconhecido",
                interrupt="transação revertida", held_out="local.prg:2 → local.prg:4"), elapsed


def main(directory):
    path = directory / "index.sqlite"
    started = perf_counter()
    db = connect(path)
    opened = (perf_counter() - started) * 1000
    count = dict(db.execute("SELECT kind,count(*) FROM fact GROUP BY kind ORDER BY kind"))
    with db:
        import_sample(db, SAMPLE)
    assert count == dict(db.execute("SELECT kind,count(*) FROM fact GROUP BY kind ORDER BY kind"))
    query_times = []
    for _ in range(5):
        started = perf_counter()
        projection = oracle(db)
        query_times.append((perf_counter() - started) * 1000)
    projection["invalidation"] = invalidation(db)
    projection["build_update"], update = control_build(db, path)
    control_validity(db, directory)
    synthetic(directory / "synthetic.sqlite")
    cli = subprocess.check_output([sys.executable, "-B", str(LAB / "index.py"), str(path),
                                   "at", DBEDIT, "97", "36", "--series", "13"])
    assert first(json.loads(cli)["matches"][0]["matches"], "chamada")["name"] == "SKIPPED"
    projection["counts"] = count
    projection["controls"] = ["reimportação", "colisão de IDs", "revisão errada", "entrada incompleta",
                              "aresta removida", "mapa de link ausente", "destino pendente", "cabeçalho corrompido", "contrato sintético"]
    db.close()
    (directory / "projection.json").write_text(json.dumps(projection, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    measure = json.loads((directory / "import.json").read_text())
    print(json.dumps(dict(python=platform.python_version(), sqlite=sqlite3.sqlite_version,
                          system=f"{platform.system()} {platform.machine()}", database_bytes=path.stat().st_size,
                          reopen_ms=opened, oracle_ms=query_times, build_switch_ms=update, load=measure)))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[2] == "--interrupt":
        import os
        conn = connect(Path(sys.argv[1]))
        activate(conn, "b", {"changed_links": ["a"]})
        os._exit(75)
    main(Path(sys.argv[1]))
