"""Aceitação do delta, incluindo as asserções operacionais do Upstream 17."""
import json
from pathlib import Path
import shutil
import sqlite3
import sys

from build import LAB, ROOT

FIXTURES = LAB.parent / "18-local-references/fixtures"


IDENTITY = (
    ("FORMAL", "PARAMETER", "X", (1, 18), [(3, 13, "R")]),
    ("FORMAL", "LOCAL", "OTHER", (2, 10), [(3, 4, "W"), (4, 11, "R")]),
    ("LOCALOWNER", "PARAMETER", "SEED", (6, 22), [(7, 15, "R")]),
    ("LOCALOWNER", "LOCAL", "X", (7, 10), [(8, 13, "R"), (9, 4, "W"), (9, 17, "R"), (10, 11, "R")]),
    ("LOCALOWNER", "LOCAL", "SPARE", (7, 21), [(8, 4, "W"), (10, 15, "R")]),
    ("LOCALOWNER", "LOCAL", "UNUSED", (7, 28), []),
)
REAL = (
    ("src/rtl/dirscan.prg", ("HB_DIRREMOVEALL", "LOCAL", "CPATH", (83, 17),
                           [(86, 7, "W"), (87, 24, "R"), (88, 24, "R"), (90, 7, "W"),
                            (90, 30, "R"), (91, 41, "R"), (94, 38, "R"), (99, 22, "R")])),
    ("src/rtl/wait.prg", ("__WAIT", "LOCAL", "CKEY", (52, 10),
                         [(65, 10, "W"), (66, 18, "R"), (67, 20, "R"), (69, 13, "W"), (77, 11, "R")])),
)


def physical(source, point, name):
    data = source.read_bytes()
    lines = data.split(b"\n")
    start = sum(len(line) + 1 for line in lines[:point["line"] - 1]) + point["column"] - 1
    assert point["interval"] == [start, start + len(name)], point
    assert data[start:start + len(name)].upper() == name.encode(), point


def acceptance(area, op, build_data, result):
    results = result["results"]
    measurements = result["timings"]
    profiles = result["profiles"]

    def check(source, spec, selected=(), state="atual", verify_bytes=True, initialization=False):
        owner, category, name, decl, uses = spec
        point = uses[0][:2] if uses else decl
        answer, timing = op.cli(area, "at", source, *point, *selected)
        op.oracle(answer, owner, decl, uses, state=state)
        declaration = answer["declaration"]
        assert answer["binding"] == "comprovado" and answer["coverage"] == "parcial", answer
        assert declaration["category"] == category and declaration["name"] == name, declaration
        inverse, inverse_timing = op.cli(area, "refs", source, declaration["identity"], *selected)
        op.oracle(inverse, owner, decl, uses, state=state)
        assert inverse["declaration"] == declaration and inverse["references"] == answer["references"]
        assert len({(ref["file"], *ref["interval"]) for ref in answer["references"]}) == len(uses)
        if verify_bytes:
            physical(source, declaration, name)
            for ref in answer["references"]:
                physical(source, ref, name)
        for line, col, role in uses:
            direct = op.at(area, source, (line, col), *selected)
            assert direct["declaration"] == declaration and direct["occurrence"]["access"] == role, direct
        if initialization:
            initial = declaration["initialization"]
            assert initial["access"] == "W" and initial["interval"] == declaration["interval"], declaration
            assert all(ref["interval"] != initial["interval"] for ref in answer["references"])
            at_decl = op.at(area, source, decl, *selected)
            assert at_decl["occurrence"]["role"] == "declaração" and at_decl["declaration"] == declaration
        else:
            assert "initialization" not in declaration
        return answer, inverse, dict(at=timing, refs=inverse_timing)

    expected_parameters = (("HB_DIRSCAN", "PARAMETER"), ("__WAIT", "PARAMETER"))
    for key, (owner, category) in zip(("real", "reservada"), expected_parameters, strict=True):
        evidence = results["real_e_reservada"][key]["declaration"]
        assert (evidence["owner"], evidence["category"]) == (owner, category)
    assert results["real_e_reservada"]["homonimo"]["declaration"]["category"] == "PARAMETER"
    results["locais_core"] = {}
    for relative, spec in REAL:
        source = ROOT / relative
        answer, inverse, timing = check(source, spec)
        results["locais_core"][source.name] = dict(ida=answer, inversa=inverse)
        measurements[source.name] = timing
        if source.name == "wait.prg":
            config = op.recipe(area, source, [ROOT / "include"], [], 0)
            results["paridade"]["reservado-gc0"] = op.parity(area, build_data, config, "reservado-gc0")

    source = area / "identity.prg"
    shutil.copyfile(FIXTURES / "identity.prg", source)
    results["identidade"] = {}
    for mode in (0, 3):
        setup = op.cli(area, "index", source, "--mode", mode)[0]
        profiles[setup["profile"]] = f"identity gc{mode}"
        selected = ("--profile", setup["profile"])
        config = op.recipe(area, source, [], [], mode)
        name = f"identity-gc{mode}"
        results["paridade"][name] = op.parity(area, build_data, config, name)
        answers = []
        for spec in IDENTITY:
            answer, _, timing = check(source, spec, selected, initialization=spec[:3] == ("LOCALOWNER", "LOCAL", "X"))
            answers.append(answer)
            if spec[:3] == ("LOCALOWNER", "LOCAL", "X"):
                measurements[name] = dict(timing, collection=setup["collection"], import_ms=setup["import_ms"])
        assert len({row["declaration"]["identity"] for row in answers}) == len(answers)
        results["identidade"][name] = answers

    limits = FIXTURES / "limits.prg"
    results["limites"] = {}
    for mode in (0, 3):
        name = f"limites-gc{mode}"
        config = op.recipe(area, limits, [], [], mode)
        results["paridade"][name] = op.parity(area, build_data, config, name)
        setup = op.cli(area, "index", limits, "--mode", mode)[0]
        profiles[setup["profile"]] = name
        selected = ("--profile", setup["profile"])
        controls = {key: op.at(area, limits, pos, *selected) for key, pos in (
            ("incremento", (5, 4)), ("composta", (6, 4)), ("endereco", (7, 23)),
            ("captura", (8, 13)), ("parametro_bloco", (9, 13)), ("uso_parametro_bloco", (9, 17)),
            ("expansao", (10, 4)), ("retorno", (11, 11)))}
        main = controls["retorno"]
        expected = [(5, 4, "RW"), (6, 4, "RW"), (7, 23, "A"), (8, 13, "R"), (11, 11, "R")]
        op.oracle(main, "LIMITS", (4, 10), expected)
        for key, role in (("incremento", "RW"), ("composta", "RW"), ("endereco", "A"), ("captura", "R"), ("retorno", "R")):
            row = controls[key]
            assert row["binding"] == "comprovado" and row["occurrence"]["access"] == role, row
            assert row["declaration"] == main["declaration"], row
            physical(limits, row["occurrence"], "X")
        for key in ("expansao",):
            op.abstains(controls[key], "atual")
            assert controls[key]["binding"] == "desconhecido", controls[key]
        assert "expressão sem origem física" in main["coverage_reasons"]["unit"]
        block = controls["parametro_bloco"]
        shadow = controls["uso_parametro_bloco"]
        assert block["declaration"]["category"] == "BLOCK_PARAMETER", block
        assert shadow["declaration"] == block["declaration"] and shadow["occurrence"]["access"] == "R", shadow
        detailed = op.at(area, limits, (6, 4), *selected, "--details")
        compound = next(row for row in detailed["references"] if row["line"] == 6)
        assert compound["native_events"] == {"A": 1, "M": 1}, detailed
        assert compound["events"] == {"M": 2}, detailed
        results["limites"][name] = controls

    before = results["identidade"]["identity-gc0"][3]
    selected = ("--profile", before["profile"])
    original = source.read_text()
    source.write_text("// edição controlada\n\n" + original.replace(
        "   RETURN x + spare", "   spare := x\n   RETURN x + spare"))
    stale = op.at(area, source, (9, 10), *selected)
    op.abstains(stale, "desatualizado", "revisão física")
    update = op.cli(area, "update", source, *selected)[0]
    changed = ("LOCALOWNER", "LOCAL", "X", (9, 10),
               [(10, 13, "R"), (11, 4, "W"), (11, 17, "R"), (12, 13, "R"), (13, 11, "R")])
    after, _, timing = check(source, changed, selected, initialization=True)
    old, old_inverse, _ = check(source, IDENTITY[3], ("--history", before["generation"]),
                               state="histórico", verify_bytes=False, initialization=True)
    reject = op.cli(area, "refs", source, before["declaration"]["identity"], *selected)[0]
    op.abstains(reject, "atual", "fora do contexto")
    assert old["declaration"] == before["declaration"] and old["references"] == before["references"]
    results["edicao_local"] = dict(antes=before, abstencao=stale, depois=after, historico=old_inverse,
                                  identidade_antiga=reject)
    measurements["edicao_local"] = dict(timing, collection=update["collection"], import_ms=update["import_ms"])

    switch = area / "switch.prg"
    shutil.copyfile(FIXTURES / "switch.prg", switch)
    setup = op.cli(area, "index", switch)[0]
    switch_config = op.recipe(area, switch, [], [], 0)
    results["paridade"]["troca-parametro"] = op.parity(area, build_data, switch_config, "troca-parametro")
    profiles[setup["profile"]] = "troca de vínculo"
    param_spec = ("SWITCHLINK", "PARAMETER", "X", (1, 22), [(3, 11, "R")])
    param, _, _ = check(switch, param_spec)
    switch.write_text(switch.read_text().replace("( x )", "(   )").replace("// LOCAL x", "LOCAL x   "))
    stale = op.at(area, switch, (3, 11))
    op.abstains(stale, "desatualizado", "revisão física")
    op.cli(area, "update", switch)
    results["paridade"]["troca-local"] = op.parity(area, build_data, switch_config, "troca-local")
    local, _, _ = check(switch, ("SWITCHLINK", "LOCAL", "X", (2, 10), [(3, 11, "R")]))
    assert local["occurrence"] == param["occurrence"]
    assert local["declaration"]["identity"] != param["declaration"]["identity"]
    assert local["declaration"]["revision"] != param["declaration"]["revision"]
    historic, _, _ = check(switch, param_spec, ("--history", param["generation"]),
                           state="histórico", verify_bytes=False)
    op.abstains(op.cli(area, "refs", switch, param["declaration"]["identity"])[0], "atual", "fora do contexto")
    assert historic["declaration"] == param["declaration"]
    results["troca_de_vinculo"] = dict(antes=param, abstencao=stale, depois=local, historico=historic)

    for legacy_version in (1, 2):
        version = op.collect(area, op.recipe(area, switch, [], [], 0))

        def old_protocol(raw):
            lines = raw.splitlines(keepends=True)[:-1]
            lines[0] = lines[0].replace(b"begin\t3\t", f"begin\t{legacy_version}\t".encode())
            return op.repair_footer(raw, lines)

        results[f"transporte_v{legacy_version}"] = op.invalid_observation(
            area, version["ticket"], old_protocol, "versão", True)
    duplicate = op.collect(area, op.recipe(area, switch, [], [], 0))
    def duplicate_bind(raw):
        lines = raw.splitlines(keepends=True)[:-1]
        i = next(i for i, row in enumerate(lines) if row.startswith(b"bind\t"))
        lines.insert(i, lines[i])
        return op.repair_footer(raw, lines)

    folder = area / "runs" / str(duplicate["ticket"])
    manifest_path = folder / "manifest.json"
    manifest = json.loads(manifest_path.read_bytes())
    events = folder / "events.tsv"
    modified = duplicate_bind(events.read_bytes())
    events.write_bytes(modified)
    manifest["stream"] = dict(sha256=op.sha(modified), bytes=len(modified))
    manifest_path.write_text(op.canonical(manifest))
    op.cli(area, "import", duplicate["ticket"])
    projected = op.at(area, switch, (3, 11), "--details")
    assert projected["count"] == 1 and projected["references"][0]["events"] == {"R": 2}, projected
    results["deduplicacao_injetada"] = dict(count=projected["count"], events={"R": 2})

    for legacy_version in (17, 18):
        legacy = area / f"legacy-{legacy_version}"
        legacy.mkdir()
        with sqlite3.connect(legacy / "index.sqlite") as db:
            db.execute(f"PRAGMA user_version={legacy_version}")
        try:
            op.db_open(legacy)
        except ValueError as exc:
            assert str(exc) == "versão de banco incompatível", exc
            results[f"sqlite_v{legacy_version}"] = str(exc)
        else:
            raise AssertionError(f"SQLite v{legacy_version} aceito")

    with op.db_open(area) as db:
        integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
        foreign_keys = list(db.execute("PRAGMA foreign_key_check"))
        assert integrity == "ok" and not foreign_keys
    results["sqlite_final"] = dict(integrity_check=integrity, foreign_key_check=foreign_keys)
    results["cobertura_obrigatoria"] = dict(
        declaracoes_por_perfil=dict(identity_gc0=6, identity_gc3=6, core_gc0=4, edicao=1, troca=2),
        usos_por_perfil=dict(identity_gc0=10, identity_gc3=10, core_gc0=16, edicao=5, troca=2),
        inicializacoes=[1, 1, 1], falsos_vinculos=0, ausentes=0, acessos_incorretos=0, duplicados=0)


if __name__ == "__main__":
    area = Path(sys.argv[1]).resolve()
    import test_live as ops
    import test_intramodule

    build_data = ops.build(area / "build")
    report = ops.scenario(area, "src/rtl/wait.prg", build_data)
    acceptance(area, ops, build_data, report)
    test_intramodule.acceptance(area, build_data, report)
    report = ops.scrub(report, area)
    projection = ops.logical(report["results"], report["profiles"])
    for name, value in (("projection", projection), ("evidence", report)):
        (area / (name + ".json")).write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
