"""Verifique os intervalos manuais, a paridade e os controles negativos."""
from collections import Counter
from copy import deepcopy

from collect13 import old
from evaluate12 import assess, site_at
from evaluate09 import regression
from evidence import evidence, totals
from hbref import contains, query, seal

DBEDIT = "src/rtl/dbedit.prg"
MAIN = (1, 11, 4)
TARGET = (10, 17, 6)
DIRECT = [
    ([(2, 18, 4)], MAIN, "expressao", None, None),
    ([(2, 25, 6)], MAIN, "referencia", TARGET, None),
    ([(3, 19, 6)], MAIN, "expressao", TARGET, None),
    ([(3, 33, 6)], MAIN, "expressao", TARGET, None),
    ([(4, 21, 4)], MAIN, "expressao", (19, 17, 4), None),
    ([(4, 27, 6)], MAIN, "expressao", TARGET, None),
    ([(5, 19, 6)], MAIN, "expressao", TARGET, None),
    ([(6, 4, 6)], MAIN, "comando", TARGET, None),
    ([(7, 4, 6)], MAIN, "comando", None, None),
    ([(7, 12, 7)], MAIN, "expressao", None, None),
    ([(7, 54, 5)], MAIN, "expressao", (22, 17, 5), None),
    ([(12, 14, 6)], TARGET, "expressao", TARGET, None),
    ([(23, 11, 6)], (22, 17, 5), "expressao", TARGET, None),
]
REAL = [
    ([(97, 36, 7)], (60, 10, 6), "expressao", (367, 17, 7), (97, 25)),
    ([(212, 26, 8)], (60, 10, 6), "expressao", (288, 17, 8), None),
    ([(274, 26, 8)], (60, 10, 6), "expressao", (288, 17, 8), None),
    ([(295, 28, 9)], (288, 17, 8), "expressao", (362, 17, 9), None),
    ([(312, 37, 9)], (288, 17, 8), "expressao", (362, 17, 9), None),
]
OTHER = [
    ([(5, 17, 3), (5, 22, 3)], (3, 10, 5), "expressao", (7, 17, 6), None),
    ([(5, 35, 7)], (3, 10, 5), "expressao", None, None),
]


def sites(origin, raw):
    result = []
    for fragment in origin["fragments"]:
        if point := fragment["origin"]:
            start, end = point["range"]
            result.append((raw.count(b"\n", 0, start) + 1, start - raw.rfind(b"\n", 0, start), end - start))
            assert raw[start:end].hex() == point["hex"]
    return result


def at(uses, unit, line, col):
    result, = [row for row in uses if contains(row["origin"], unit, line, col)]
    return result


def grade(case, uses, oracle, raw, coverage_only=False):
    functions = {f["id"]: f["origin"] for f in case["functions"] if f["accepted"] and not f["synthetic"]}
    positions = {ident: sites(origin, raw) for ident, origin in functions.items()}
    blocks = {row["id"]: site_at(raw, row) for row in case["native"]["block"]}
    details = []
    seen = set()
    for physical, owner, kind, target, block in oracle:
        matches = [row for row in uses if sites(row["origin"], raw) == physical]
        actual = matches[0] if len(matches) == 1 else None
        verdict = "erro" if len(matches) > 1 else "omissao"
        if actual:
            seen.add(actual["id"])
            expected_state = "declaracao_local_comprovada" if target else "sem_definicao_local_comprovada"
            correct = (actual["state"] == expected_state and actual["kind"] == kind and
                       positions.get(actual["owner"]) == [owner] and
                       positions.get(actual["declaration"], []) == ([target] if target else []) and
                       blocks.get(actual["block"]) == block)
            verdict = ("acerto" if correct else "abstencao" if actual["kind"] == "sintaxe" else "erro")
        details.append(dict(sites=physical, result=verdict, use=actual and actual["id"],
                            state=actual and actual["state"]))
    counts = Counter(dict.fromkeys(("acerto", "erro", "omissao", "extra", "abstencao"), 0))
    counts.update(row["result"] for row in details)
    if not coverage_only:
        counts["extra"] = len({row["id"] for row in uses} - seen)
    return dict(counts=dict(counts), details=details)


def runtime(folder, expected):
    work = folder / "objects"
    work.mkdir()
    built = old.run([old.BIN.with_name("hbmk2"), "direct.prg", "-quiet", "-trace", "-gtstd",
                     "-workdir=" + str(work), "-ocontrol"], folder)
    assert any(str(old.BIN).encode() in line for line in built.stdout.splitlines())
    run = old.run([folder / "control"], folder)
    assert run.stdout == expected and not run.stderr, (run.stdout, run.stderr)
    return dict(stdout=run.stdout.decode(), stderr=old.channel(run.stderr),
                status=run.returncode, build_status=built.returncode, verified_A_path=True)


def mutate(case, events, origin, uses):
    unit = case["unit"]
    a, b = [at(uses, unit, 3, col) for col in (19, 33)]
    swapped = deepcopy(events)
    first, second = [next(row for row in swapped["syntax"] if row["expression"] == item["id"])
                     for item in (a, b)]
    first["expression"], second["expression"] = second["expression"], first["expression"]
    rejected_swap = evidence(case, swapped, origin)
    changed = [at(rejected_swap, unit, 3, col)["state"] for col in (19, 33)]
    assert changed == ["selecao_ambigua_ou_proprietario_desconhecido"] * 2
    unchanged = [row for row in rejected_swap if row["id"] not in {a["id"], b["id"]}]
    assert unchanged == [row for row in uses if row["id"] not in {a["id"], b["id"]}]
    ref = at(uses, unit, 2, 25)
    missing = deepcopy(events)
    missing["association"] = [row for row in missing["association"] if row["event"] != ref["association"]]
    rejected_missing = evidence(case, missing, origin)
    row = at(rejected_missing, unit, 2, 25)
    assert row["state"] == "associacao_local_sem_cadeia_completa" and row["declaration"] is None
    assert sum(r != original for r, original in zip(rejected_missing, uses, strict=True)) == 8
    return dict(swapped=changed, removed_association=ref["association"], reference_after_removal=row)


def checks(data):
    unit = DBEDIT
    point = query(data, unit, "original", None, "target", 97, 36, None)
    call, = point["chamadas"]
    assert call["target"]["name"] == "SKIPPED" and call["block"]
    inverse = query(data, unit, "original", point["revision"], "uses", call["declaration"])
    block = query(data, unit, "original", None, "block", call["block"])
    owner = query(data, unit, "original", None, "function", call["owner"])
    assert inverse["chamadas"] == block["chamadas"] == [inverse["chamadas"][0]]
    assert inverse["chamadas"][0] in owner["chamadas"]
    reference, = query(data, "direct.prg", "original", None, "target", 2, 25, None)["referencias"]
    direct = query(data, "direct.prg", "original", None, "uses", reference["declaration"])
    assert len(direct["referencias"]) == 1 and len(direct["chamadas"]) == 7
    reference_unit = query(data, "direct.prg", "original", None, "target", 2, 25, None)
    other_unit = query(data, "other.prg", "original", None, "target", 5, 17, None)
    other_target, = other_unit["chamadas"]
    assert reference_unit["revision"] != other_unit["revision"]
    assert (reference["symbol"], reference["declaration"]) == (other_target["symbol"], other_target["declaration"])
    assert other_target["target"]["origin"]["fragments"][0]["origin"]["path"] == "other.prg"
    assert reference["target"]["origin"]["fragments"][0]["origin"]["path"] == "direct.prg"
    damaged = deepcopy(data)
    victim = next(row for row in damaged["cases"] if row["unit"] == "direct.prg")
    victim["events"]["association"].pop()
    removed = query(damaged, "direct.prg", "original", None, "at", 2, 25, None)
    victim.pop("uses")
    incomplete = query(damaged, "direct.prg", "original", None, "at", 2, 25, None)
    reasons = {
        "missing_profile": query(data, unit, "ausente", None, "at", 97, 36, None)["reason"],
        "revision_from_homonym_unit": query(data, "other.prg", "original", reference_unit["revision"],
                                             "uses", reference["declaration"])["reason"],
        "wrong_revision": query(data, unit, "original", "0" * 64, "at", 97, 36, None)["reason"],
        "removed_association": removed["reason"],
        "incomplete_data": incomplete["reason"],
        "invalid_unit": query(data, "invalid.prg", "original", None, "at", 2, 11, None)["reason"],
    }
    assert reasons == dict(missing_profile="perfil_ausente", wrong_revision="revisao_errada",
                           revision_from_homonym_unit="revisao_errada",
                           removed_association="dados_incompletos_ou_evento_removido",
                           incomplete_data="dados_incompletos_ou_evento_removido",
                           invalid_unit="unidade_invalida_ou_sem_paridade")
    return reasons


def project(case, trace, origin, uses):
    keep = ("unit", "profile", "options", "valid", "parity", "B_equals_C", "files", "revision", "runs",
            "flow_hashes", "native_stream", "calls_stream")
    output = {key: case[key] for key in keep}
    output["counts"] = totals(trace, uses)
    output["functions"] = [dict(id=f["id"], name=f["registered_name"], scope=f["function_scope"],
                                origin=origin(f["origin"]["sequence"]))
                           for f in case["functions"] if f["accepted"] and not f["synthetic"]]
    output["blocks"] = case["native"]["block"]
    output["frames"] = case["native"]["frame"]
    output["frame_dispositions"] = case["native"]["disposition"]
    output["events"] = trace
    output["uses"] = uses
    output["integrity"] = seal(output)
    return output


def evaluate(info, cases, inputs_by_key, original, edited):
    results = dict(schema=1, core=old.UPSTREAM, build=info, cases=[], controls=[], evaluation={})
    evaluation = results["evaluation"]
    edited_oracle = [*DIRECT]
    edited_oracle[6] = ([(5, 19, 6)], MAIN, "expressao", (16, 17, 6), None)
    oracles = {("direct.prg", "original"): DIRECT, ("direct.prg", "editado"): edited_oracle,
               ("other.prg", "original"): OTHER, (DBEDIT, "original"): REAL}
    for case, trace, origin, uses in cases:
        unit, profile = key = case["unit"], case["profile"]
        raw = (inputs_by_key[key] / unit).read_bytes()
        assert all(all(items.values()) for items in case["parity"].values()) and all(case["B_equals_C"].values())
        assert case["valid"] == (unit not in {"invalid.prg", "outer-param.prg"}), case["runs"]["A"]
        published = project(case, trace, origin, uses)
        bucket = "controls" if unit == old.REAL else "cases"
        if bucket == "controls":
            published = {k: published[k] for k in ("unit", "profile", "valid", "parity", "B_equals_C",
                                                    "runs", "flow_hashes", "counts")}
        results[bucket].append(published)
        if key in oracles:
            score = grade(case, uses, oracles[key], raw, coverage_only=unit == DBEDIT)
            evaluation[" ".join(key)] = score
            expected_abstention = int(unit == "direct.prg")
            assert score["counts"] == dict(acerto=len(oracles[key]) - expected_abstention,
                                          erro=0, omissao=0, extra=0, abstencao=expected_abstention), score
            if expected_abstention:
                assert score["details"][0]["state"] == "objeto_reescrito_na_construcao", score
        if key == ("direct.prg", "original"):
            evaluation["mutations"] = mutate(case, trace, origin, uses)
            reference = at(uses, unit, 2, 25)
            rec = at(uses, unit, 12, 14)
            late = at(uses, unit, 23, 11)
            sel = {row["event"]: row for row in trace["select"]}
            assert sel[reference["selections"][0]]["has_function"] == 0
            assert all(sel[row["selections"][0]]["at_emission"] == reference["declaration"] for row in (rec, late))
            assert reference["conversion"] and len(reference["operations"]) == 1
        if unit in (DBEDIT, "nested.prg"):
            score = assess(case, raw)
            assert score["bindings"] == {"acerto": len(score["uses"])} and not score["extra_block_uses"], score
            if unit == DBEDIT:
                by_event = {row["event"]: row for row in trace["select"]}
                for item in evaluation[" ".join(key)]["details"]:
                    row = next(row for row in uses if row["id"] == item["use"])
                    select = by_event[row["selections"][0]]
                    assert not select["has_function"] and select["event"] < row["association"] < row["final"]
                evaluation["dbedit_variables"] = score
                assert not any(contains(row["origin"], unit, 285, 48) for row in uses)
            else:
                outer, inner = case["native"]["frame"]
                capture, = case["native"]["capture"]
                row, = case["native"]["table"]
                assert inner["parent"] == outer["id"] == capture["frame"] == row["frame"]
                assert row["capture"] == capture["id"]
                evaluation["nested_table"] = row
        if unit == "outer-param.prg":
            assert "E0005" in case["runs"]["A"]["diagnostic"]
            assert all(row["declaration"] is None for row in case["uses"])
            evaluation["outer_param"] = dict(diagnostic=case["runs"]["A"]["diagnostic"], uses=case["uses"])
        if unit == "invalid.prg":
            assert uses and all(row["state"] == "unidade_invalida_ou_sem_paridade" for row in uses)
        if unit == old.REAL:
            evaluation["composite_declaration"] = regression(case)
        if unit == "other.prg":
            assert not any(contains(row["origin"], unit, 4, 17) for row in uses)
            assert at(uses, unit, 5, 17)["origin"]["classification"] == "composta_completa"
        if unit == "partial.prg":
            partial = at(uses, unit, 3, 17)
            assert partial["origin"]["classification"] == "parcial" and partial["declaration"], partial
            expected = [(3, 17, 3)]
            assert sites(partial["origin"], raw) == expected
            declaration = next(row for row in published["functions"] if row["id"] == partial["declaration"])
            assert sites(declaration["origin"], raw) == [(5, 17, 6)]
            evaluation["partial"] = partial
        if unit == "optimized.prg":
            array, folded, normal = [at(uses, unit, *point) for point in ((2, 15), (3, 11), (3, 26))]
            assert (array["state"], folded["state"], normal["state"]) == (
                "operacao_nativa_sem_chamada" if profile == "extopt" else "sem_definicao_local_comprovada",
                "expressao_reduzida", "sem_definicao_local_comprovada"), uses
            abbreviated = at(uses, unit, 6, 11)
            assert abbreviated["name_transformed"] and abbreviated["name"] == "SUBSTR", abbreviated
            assert abbreviated["state"] == "sem_definicao_local_comprovada"
            evaluation["optimized " + profile] = [array, folded, normal, abbreviated]
    evaluation["execution"] = dict(original=runtime(original, b"21"), editado=runtime(edited, b"48"))
    evaluation["queries"] = checks(results)
    return results
