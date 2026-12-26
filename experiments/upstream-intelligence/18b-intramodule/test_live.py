"""Controles de aceitação com oráculos físicos definidos neste arquivo."""
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from time import perf_counter
import uuid

from build import LAB, PRIOR, ROOT, build, sha
from live import (canonical, collect, db_open, import_run, invoke, milliseconds,
                  recipe)
from transport import checksum


def cli(area, *args, code=0):
    start = perf_counter()
    command = [sys.executable, "-B", str(LAB / "live.py"), str(area), *map(str, args)]
    run = subprocess.run(command, capture_output=True, check=False)
    response = json.loads(run.stdout)
    assert run.returncode == code, (command, run.returncode, response, run.stderr.decode())
    return response, dict(process_ms=milliseconds(start), response_bytes=len(run.stdout))


def at(area, source, pos, *options, **kwargs):
    return cli(area, "at", source, *pos, *options, **kwargs)[0]


def references(answer):
    return [(ref["line"], ref["column"], ref["access"]) for ref in answer["references"]]


def oracle(answer, owner, declaration, uses, state="atual"):
    assert answer["state"] == state, answer
    assert "declaration" in answer, answer
    decl = answer["declaration"]
    assert (decl["line"], decl["column"], decl["owner"]) == (*declaration, owner), answer
    assert references(answer) == uses, answer
    assert answer["count"] == len(uses), answer


def abstains(answer, state, reason=None):
    assert answer["state"] == state and "declaration" not in answer and "references" not in answer, answer
    if reason:
        assert reason in answer["reason"], answer


def parity(area, build_data, config, name, expected_status=0, parity_root=None):
    if parity_root is None:
        parity_root = area / "parity"
    parity_root.mkdir(exist_ok=True)
    output = parity_root / name
    triples = []
    for flavour, enabled in (("reference", False), ("observed", False), ("observed", True)):
        events = parity_root / (name + ".tsv")
        process, artifacts, argv, elapsed = invoke(config, build_data["binaries"][flavour]["path"],
                                                   output, uuid.uuid4().hex if enabled else None, events)
        assert process.returncode == expected_status, (name, process.stderr)
        triples.append((process.returncode, process.stdout, process.stderr, artifacts, argv, elapsed))
        if enabled:
            assert events.is_file(), name
        else:
            assert not events.exists(), name
        shutil.rmtree(output)
    status, stdout, stderr, products, argv, _ = triples[0]
    assert all(row[:4] == triples[0][:4] and row[4][1:] == argv[1:] for row in triples), name
    if status == 0:
        assert set(Path(name).suffix for name in products) == {".c", ".ppo", ".ppt"}, products.keys()
    return dict(status=status, stdout=stdout.decode(), stderr=stderr.decode(),
                products={name: dict(bytes=len(data), sha256=sha(data)) for name, data in products.items()},
                modes=["oficial", "instrumentado desligado", "instrumentado ligado"],
                compile_ms=[row[-1] for row in triples])


def paths(evidence):
    return {row["path"]: row["sha256"] for row in evidence["dependencies"]}


def invalid_observation(area, ticket, transform, expected, recompute=False):
    folder = area / "runs" / str(ticket)
    log = folder / "events.tsv"
    log.write_bytes(transform(log.read_bytes()))
    if recompute:
        manifest_path = folder / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        damaged = log.read_bytes()
        manifest["stream"] = dict(sha256=sha(damaged), bytes=len(damaged))
        manifest_path.write_text(canonical(manifest))
    response = cli(area, "import", ticket, code=2)[0]
    assert expected in response["reason"], response
    return response


def repair_footer(raw, lines):
    payload = b"".join(lines)
    status = raw.splitlines()[-1].split(b"\t")[-1].decode()
    return payload + f"end\t{len(lines)}\t{checksum(payload)}\t{status}\n".encode()


def pending(raw):
    records = raw.splitlines(keepends=True)[:-1]
    first = next(i for i, line in enumerate(records) if line.startswith(b"retire\t"))
    del records[first]
    return repair_footer(raw, records)


def incompatible_origin(raw):
    records = raw.splitlines(keepends=True)[:-1]
    tokens = {int(line.split(b"\t")[3]) for line in records if line.startswith(b"decl\t")}
    for i, line in enumerate(records):
        if line.startswith(b"token\t") and int(line.split(b"\t")[1]) in tokens:
            columns = line.split(b"\t")
            columns[3] = str(int(columns[3]) + 1).encode()
            records[i] = b"\t".join(columns)
            break
    return repair_footer(raw, records)


def scenario(area, reserved, build_data):
    fixtures = area / "fixture"
    (fixtures / "first").mkdir(parents=True)
    (fixtures / "second").mkdir()
    for name in ("edit.prg", "control.prg", "second/branch.ch"):
        shutil.copyfile(PRIOR / "fixtures" / name, fixtures / name)
    source, control = fixtures / "edit.prg", fixtures / "control.prg"
    prior, fallback = fixtures / "first/branch.ch", fixtures / "second/branch.ch"
    directories = [prior.parent, fallback.parent]
    options = ("-I", directories[0], "-I", directories[1])
    core = ROOT / "src/rtl/dirscan.prg"
    reserved_path = ROOT / reserved
    include = ROOT / "include"
    real_config = recipe(area, core, [include], [], 0)
    config = recipe(area, source, directories, [], 0)
    second = recipe(area, control, [], [], 0)
    mode3_config = recipe(area, source, directories, ["EXTRA=1"], 3)
    only_mode3 = recipe(area, source, directories, [], 3)
    expected_before = [(8, 13, "R"), (10, 11, "R")]
    expected_after = [(10, 13, "R"), (12, 4, "W"), (12, 26, "R"), (13, 11, "R")]
    expected_without_branch = expected_after[1:]
    results = {}
    timings = {}

    real_index = cli(area, "index", core, "-I", include)[0]
    real = at(area, core, (76, 53), "--details")
    oracle(real, "HB_DIRSCAN", (75, 22), [(76, 53, "R")])
    inverse = cli(area, "refs", core, real["declaration"]["identity"])[0]
    oracle(inverse, "HB_DIRSCAN", (75, 22), [(76, 53, "R")])
    homonym = at(area, core, (51, 28))
    assert homonym["declaration"]["owner"] == "HB_DOSCAN" and homonym["declaration"]["name"] == "CPATH"
    assert (76, 53, "R") not in references(homonym)
    assert {Path(path).name for path in paths(real)} == {"dirscan.prg", "directry.ch", "fileio.ch"}
    held_index = cli(area, "index", reserved_path, "-I", include)[0]
    held = at(area, reserved_path, (56, 15))
    oracle(held, "__WAIT", (49, 18), [(56, 15, "R"), (56, 63, "R")])
    oracle(cli(area, "refs", reserved_path, held["declaration"]["identity"])[0],
           "__WAIT", (49, 18), [(56, 15, "R"), (56, 63, "R")])
    results["real_e_reservada"] = dict(real=real, homonimo=homonym, reservada=held)
    timings["real"], timings["reservada"] = real_index, held_index

    initial = cli(area, "index", source, *options)[0]
    before, timings["consulta_antes_1"] = cli(area, "at", source, 10, 11)
    measured_before, timings["consulta_antes_detalhada"] = cli(area, "at", source, 10, 11, "--details")
    timings["consulta_antes_detalhada"].update(measured_before["timing_ms"])
    oracle(before, "LIVEUNIT", (3, 20), expected_before)
    oracle(at(area, source, (13, 11)), "HOMONYM", (12, 19), [(13, 11, "R")])
    assert str(fallback) in paths(measured_before)
    assert [entry["path"] for entry in measured_before["provenance"]["attempts"]] == [
        str(fixtures / "branch.ch"), str(prior)]
    repeated = cli(area, "import", initial["generation"])[0]
    assert repeated["idempotent"] and repeated["counts"] == initial["counts"], repeated

    results["paridade"] = {
        name: parity(area, build_data, cfg, name)
        for name, cfg in (("real-gc0", real_config), ("fixture-gc0", config),
                          ("fixture-gc3", only_mode3), ("fixture-define-gc3", mode3_config))
    }
    assert results["paridade"]["fixture-gc0"]["products"]["edit.c"] != \
        results["paridade"]["fixture-gc3"]["products"]["edit.c"]
    pure_mode3 = cli(area, "index", source, *options, "--mode", 3)[0]
    extra_mode3 = cli(area, "index", source, *options, "--mode", 3, "-D", "EXTRA=1")[0]
    profiles = {entry["profile"]: label for entry, label in
                [(initial, "gc0"), (pure_mode3, "gc3"), (extra_mode3, "gc3+EXTRA"),
                 (real_index, "Core dirscan"), (held_index, "Core reservado")]}
    selected0, selected3, selected_extra = [["--profile", item["profile"]]
                                           for item in (initial, pure_mode3, extra_mode3)]
    ambiguous = at(area, source, (10, 11))
    abstains(ambiguous, "desconhecido", "perfis ambíguos")
    assert set(ambiguous["profiles"]) == {initial["profile"], pure_mode3["profile"], extra_mode3["profile"]}
    mode3 = at(area, source, (10, 11), *selected3)
    oracle(mode3, "LIVEUNIT", (3, 20), expected_before)
    with_define = at(area, source, (10, 11), *selected_extra)
    oracle(with_define, "LIVEUNIT", (3, 20), [(5, 13, "R"), *expected_before])
    results["perfis"] = dict(ambigua=ambiguous, gc3=mode3, define=with_define)

    # Deterministic interleaving: collect A, collect/import B, edit A, collect/import A', import A late.
    old = collect(area, config)
    independent = collect(area, second)
    independent_index = cli(area, "import", independent["ticket"])[0]
    profiles[independent["profile"]] = "independente"
    control_before = at(area, control, (2, 11))
    oracle(control_before, "INDEPENDENT", (1, 23), [(2, 11, "R")])

    original = source.read_text()
    edited = "// edição controlada\n\n" + original.replace("   RETURN xValue",
        "   xValue := CloneValue( xValue )\n   RETURN xValue", 1)
    source.write_text(edited)
    stale_before = at(area, source, (10, 11), *selected0)
    abstains(cli(area, "verify", source, *selected0)[0], "desatualizado", "revisão física")
    abstains(stale_before, "desatualizado", "revisão física")
    # A different ticket with the old manifest is also stale before A' is imported.
    before_promotion = cli(area, "import", old["ticket"], code=2)[0]
    abstains(before_promotion, "inválido", "revisão física")
    same_revision_older = collect(area, config)
    update = cli(area, "update", source, *selected0)[0]
    after, timings["consulta_depois"] = cli(area, "at", source, 13, 11, *selected0)
    oracle(after, "LIVEUNIT", (5, 20), expected_after)
    historical = at(area, source, (10, 11), "--history", initial["generation"])
    oracle(historical, "LIVEUNIT", (3, 20), expected_before, state="histórico")
    extra_stale = at(area, source, (10, 11), *selected_extra)
    abstains(extra_stale, "desatualizado")
    old_identity = before["declaration"]["identity"]
    abstains(cli(area, "refs", source, old_identity, *selected0)[0], "atual", "fora do contexto")
    historical_inverse = cli(area, "refs", source, old_identity, "--history", initial["generation"])[0]
    oracle(historical_inverse, "LIVEUNIT", (3, 20), expected_before, state="histórico")
    late_same = cli(area, "import", same_revision_older["ticket"], code=2)[0]
    abstains(late_same, "inválido", "anterior à geração ativa")
    late = cli(area, "import", old["ticket"], code=2)[0]
    abstains(late, "inválido", "anterior à geração ativa")
    assert at(area, source, (13, 11), *selected0) == after
    assert at(area, control, (2, 11)) == control_before
    results["edicao_prg"] = dict(antes=before, abstencao=stale_before, depois=after, historico=historical,
                                 importacao_entre_coleta_e_edicao=before_promotion)
    timings["atualizacao_prg"] = update
    results["intercalamento"] = dict(retardada=late, mesma_revisao=late_same,
                                    antiga=old["ticket"], ativa=update["generation"],
                                    independente=control_before, outro_perfil=extra_stale,
                                    execucao="intercalamento determinístico")

    prior.write_text("#define HB17_USE 0\n")
    fallback_hash = sha(fallback.read_bytes())
    shadow = at(area, source, (13, 11), *selected0)
    abstains(shadow, "desatualizado", "novo candidato")
    result = cli(area, "update", source, *selected0)[0]
    selected = at(area, source, (13, 11), *selected0, "--details")
    oracle(selected, "LIVEUNIT", (5, 20), expected_without_branch)
    assert str(prior) in paths(selected) and str(fallback) not in paths(selected)
    assert sha(fallback.read_bytes()) == fallback_hash
    results["sombreamento"] = dict(abstencao=shadow, resolucao=selected, anterior_preservado=fallback_hash)
    timings["atualizacao_sombra"] = result

    prior.write_text("#define HB17_USE 1\n")
    stale_ch = at(area, source, (13, 11), *selected0)
    abstains(stale_ch, "desatualizado", "revisão física")
    # Crash after inserts and pointer write, before commit. The old active row remains only historical/stale.
    changing = collect(area, config)
    child = subprocess.run([sys.executable, "-B", __file__, "--interrupt", str(area),
                            str(changing["ticket"])], check=False)
    assert child.returncode == 75, child.returncode
    with db_open(area) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not list(db.execute("PRAGMA foreign_key_check"))
        for table in ("generation", "dependency", "missing", "declaration", "reference", "position_gap"):
            key = "id" if table == "generation" else "generation"
            assert not db.execute(f"SELECT 1 FROM {table} WHERE {key}=?", (changing["ticket"],)).fetchall()
        assert db.execute("SELECT generation FROM active WHERE unit=? AND profile=?",
                          (str(source), selected0[1])).fetchone()[0] == result["generation"]
    after_crash = at(area, source, (13, 11), *selected0)
    assert after_crash == stale_ch
    recovered = cli(area, "update", source, *selected0)[0]
    refreshed = at(area, source, (13, 11), *selected0)
    oracle(refreshed, "LIVEUNIT", (5, 20), expected_after)
    assert at(area, control, (2, 11)) == control_before
    results["edicao_ch"] = dict(abstencao=stale_ch, recuperada=refreshed, independente=control_before)
    results["atomicidade"] = dict(saida=75, integrity_check="ok", foreign_key_check=[],
                                 ausente=changing["ticket"], apos_interrupcao=after_crash,
                                 apos_recuperacao=refreshed)
    timings["atualizacao_ch_recuperacao"] = recovered

    truncated = collect(area, config)
    mixed = collect(area, config)
    pending_run = collect(area, config)
    mismatch = collect(area, config)
    unsupported = collect(area, config, sink=Path("/dev/full"))
    recovered_collection = recovered["collection"]
    assert unsupported["status"] == recovered_collection["status"] == 0
    assert unsupported["products"] == recovered_collection["products"]
    assert unsupported["diagnostics"] == recovered_collection["diagnostics"] == ""
    logs = [area / "runs" / str(ticket) for ticket in
            (unsupported["ticket"], recovered_collection["ticket"])]
    assert all((logs[0] / name).read_bytes() == (logs[1] / name).read_bytes() for name in ("stdout", "stderr"))
    sink = cli(area, "import", unsupported["ticket"], code=2)[0]
    abstains(sink, "inválido", "sem fluxo")
    assert at(area, source, (13, 11), *selected0) == refreshed
    raw_truncated = invalid_observation(area, truncated["ticket"], lambda raw: raw[:-7], "fluxo truncado", True)
    other = (area / "runs" / str(pending_run["ticket"]) / "events.tsv").read_bytes()
    bad_run = invalid_observation(area, mixed["ticket"], lambda _: other, "execução incompatível", True)
    bad_pending = invalid_observation(area, pending_run["ticket"], pending, "IDs pendentes", True)
    bad_origin = invalid_observation(area, mismatch["ticket"], incompatible_origin, "origem incompatíveis", True)

    source.write_text(edited.replace("   RETURN xValue", "   RETURN (", 1))
    bad_compile = collect(area, config)
    assert bad_compile["status"] == 1 and "Error" in bad_compile["diagnostics"], bad_compile
    compile_rejected = cli(area, "import", bad_compile["ticket"], code=2)[0]
    abstains(compile_rejected, "inválido", "compilação inválida")
    results["paridade"]["fixture-invalida"] = parity(area, build_data, config, "fixture-invalida", 1)
    invalid_query = at(area, source, (13, 11), *selected0)
    abstains(invalid_query, "desatualizado", "revisão física")
    results["falhas"] = dict(compilador=bad_compile["status"], diagnostico=bad_compile["diagnostics"],
                            compilacao=compile_rejected, consulta=invalid_query, truncado=raw_truncated,
                            misturado=bad_run, ids=bad_pending, origem=bad_origin,
                            escrita=dict(compiler_status=unsupported["status"], produtos=unsupported["products"],
                                         observador=sink))
    assert at(area, control, (2, 11)) == control_before

    with db_open(area) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not list(db.execute("PRAGMA foreign_key_check"))
        assert db.execute("SELECT count(*) FROM generation WHERE id IN (?,?,?,?,?,?,?,?)",
                          tuple(row["ticket"] for row in (truncated, mixed, pending_run, mismatch,
                                                         unsupported, bad_compile, old, same_revision_older))).fetchone()[0] == 0
        count = {table: db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                 for table in ("generation", "active", "dependency", "missing", "declaration", "reference", "position_gap")}
    results["repeticao"] = dict(idempotencia=repeated["idempotent"], contagens=count)
    return dict(results=results, timings=timings, build=build_data, profiles=profiles,
                sizes=dict(database=(area / "index.sqlite").stat().st_size,
                           transport=sum(path.stat().st_size for path in (area / "runs").glob("*/events.tsv"))),
                sqlite=sqlite3.sqlite_version)


def scrub(value, area):
    if isinstance(value, str):
        return value.replace(str(area), "$AREA").replace(str(ROOT), "$ROOT")
    if isinstance(value, list):
        return [scrub(child, area) for child in value]
    if isinstance(value, dict):
        return {scrub(key, area): scrub(child, area) for key, child in value.items()}
    return value


def logical(value, profiles):
    # Compare directly observed locations, roles, decisions, status, hashes of source revisions and counts.
    # Run-local argv/product paths, UUIDs, hardware timestamps and measurements are audited separately.
    if isinstance(value, str):
        return profiles.get(value, value)
    if isinstance(value, list):
        values = [logical(child, profiles) for child in value]
        return sorted(values) if values and all(item in profiles.values() for item in values) else values
    if isinstance(value, dict):
        skip = {"stamp", "timing_ms", "compile_ms", "collection", "products", "produtos"}
        return {key: logical(child, profiles) for key, child in value.items() if key not in skip}
    return value


if __name__ == "__main__":
    if sys.argv[1] == "--interrupt":
        import_run(Path(sys.argv[2]), int(sys.argv[3]), before_commit=lambda: os._exit(75))
    else:
        area = Path(sys.argv[1])
        # The caller supplies a withheld file after the implementation is in place.
        result = scrub(scenario(area, sys.argv[2], build(area / "build")), area)
        projection = logical(result["results"], result["profiles"])
        (area / "projection.json").write_text(json.dumps(projection, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
        (area / "evidence.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
