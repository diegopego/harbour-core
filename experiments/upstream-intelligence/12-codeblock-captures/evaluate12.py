"""Gabaritos independentes, mutações e controles dirigidos."""
from collections import Counter
from copy import deepcopy

from bindings12 import link
from hbcapture import query, seal
from evaluate09 import SLOTS, coordinates, grade, regression
from evaluate11 import ALERT_REFERENCE, ALERT_STATIC, audit_access, audit_statics, interval, locate, owners

DBEDIT = "src/rtl/dbedit.prg"
ALERT = "src/rtl/alert.prg"

# Declarações: categoria e posição física. Usos: posição, índice no
# gabarito de declarações, acesso, vínculo e posição do bloco que usa.
ORACLE = {
    "escape.prg": (
        [("PARAMETER", (1, 18, 5)), ("LOCAL", (2, 10, 5)), ("BLOCK_PARAMETER", (3, 14, 3))],
        [((3, 20, 3), 2, "R", "parameter", (3, 11)),
         ((3, 26, 5), 1, "R", "capture", (3, 11)),
         ((3, 34, 5), 1, "R", "capture", (3, 11)),
         ((3, 42, 5), 0, "R", "capture", (3, 11))]),
    "siblings.prg": (
        [("STATIC", (1, 8, 6)), ("PARAMETER", (3, 16, 4)), ("LOCAL", (4, 10, 6)),
         ("BLOCK_PARAMETER", (5, 16, 4)), ("BLOCK_PARAMETER", (6, 16, 4))],
        [((4, 20, 4), 1, "R", None, None),
         ((5, 23, 6), 2, "W", "capture", (5, 13)),
         ((5, 33, 4), 3, "R", "parameter", (5, 13)),
         ((6, 23, 6), 2, "R", "capture", (6, 13)),
         ((6, 32, 4), 4, "R", "parameter", (6, 13)),
         ((6, 39, 6), 0, "R", "static", (6, 13))]),
    "nested.prg": (
        [("LOCAL", (2, 10, 5)), ("BLOCK_PARAMETER", (3, 19, 3))],
        [((3, 25, 5), 0, "R", "capture", (3, 16)),
         ((3, 33, 3), 1, "R", "parameter", (3, 16))]),
    DBEDIT: (
        [("LOCAL", (67, 23, 7)), ("BLOCK_PARAMETER", (97, 28, 5)),
         ("PARAMETER", (288, 53, 7)), ("PARAMETER", (367, 26, 5)), ("PARAMETER", (367, 33, 7))],
        [((97, 45, 5), 1, "R", "parameter", (97, 25)),
         ((97, 52, 7), 0, "R", "capture", (97, 25)),
         ((187, 4, 7), 0, "W", None, None),
         ((295, 14, 7), 2, "R", None, None),
         ((373, 12, 5), 3, "R", None, None),
         ((374, 27, 7), 4, "R", None, None)]),
}


def rename(raw):
    result = bytearray(raw)
    for site in ((5, 16, 4), (5, 33, 4)):
        start, end = interval(raw, site)
        assert raw[start:end] == b"same"
        result[start:end] = b"arg1"
    return bytes(result)


def site_at(raw, row):
    if not row:
        return None
    parts = row["origin"]["fragments"]
    if len(parts) != 1 or not parts[0]["origin"]:
        return None
    start = parts[0]["origin"]["range"][0]
    return raw.count(b"\n", 0, start) + 1, start - raw.rfind(b"\n", 0, start)


def assess(case, raw):
    expected_declarations, expected_uses = ORACLE[case["unit"]]
    declarations = [locate(case, raw, "declarations", site) for _, site in expected_declarations]
    blocks = {row["id"]: row for row in case["native"]["block"]}
    uses = []
    for site, decl_index, access, relation, block_site in expected_uses:
        actual = locate(case, raw, "uses", site)
        declaration = declarations[decl_index]
        actual_block = site_at(raw, blocks.get(actual.get("block"))) if actual else None
        correct = (actual and declaration and declaration["eligible"] and actual["declaration"] == declaration["id"]
                   and actual.get("relation") == relation
                   and actual_block == block_site)
        binding = ("falta" if not actual else "abstencao" if not actual["declaration"] else
                   "acerto" if correct else "erro")
        uses.append(dict(site=site, expected_declaration=expected_declarations[decl_index][1],
                         binding=binding, block_site=actual_block, access=bool(actual and actual["access"] == access),
                         expression=actual and actual["id"]))
    expected_ids = {row["expression"] for row in uses}
    extras = [row["id"] for row in case["uses"] if row.get("block") and row["id"] not in expected_ids]
    scored_declarations = [{"site": site, "category": category, "id": actual and actual["id"],
                            "correct": bool(actual and actual["eligible"] and actual["category"] == category)}
                           for (category, site), actual in zip(expected_declarations, declarations, strict=True)]
    return {"declarations": scored_declarations, "uses": uses, "extra_block_uses": extras,
            "bindings": dict(Counter(row["binding"] for row in uses)),
            "access_correct": sum(row["access"] for row in uses)}


def fixtures(cases, read, original_escape):
    results = {}
    for case in cases:
        key = case["unit"], case["profile"]
        if case["unit"] not in ORACLE:
            continue
        raw = read(*key)
        score = assess(case, raw)
        assert all(row["correct"] for row in score["declarations"]), (key, score, case["native"]["block"])
        assert score["bindings"] == {"acerto": len(ORACLE[case["unit"]][1])}, (key, score, case["native"]["block"])
        assert score["access_correct"] == len(score["uses"]) and not score["extra_block_uses"], (key, score, case["native"]["block"])
        results[" ".join(key)] = score
    pair = read("siblings.prg", "original")
    # Mutate the identity projection after linkage, so the oracle must identify
    # both wrong homonyms independently even if position/grafia are identical.
    siblings = next(case for case in cases if (case["unit"], case["profile"]) == ("siblings.prg", "original"))
    swapped = deepcopy(siblings)
    ids = [row["id"] for row in swapped["native"]["parameter"]]
    mapping = dict(zip((f"P{i}" for i in ids), (f"P{i}" for i in reversed(ids)), strict=True))
    for row in swapped["uses"]:
        row["declaration"] = mapping.get(row["declaration"], row["declaration"])
    swapped_score = assess(swapped, pair)["bindings"]
    assert swapped_score == {"acerto": 4, "erro": 2}, swapped_score
    missing = deepcopy(original_escape)
    removed = missing["native"]["capture"].pop(0)
    missing["declarations"], missing["uses"] = link(missing)
    removed_score = assess(missing, read("escape.prg", "original"))["bindings"]
    assert removed_score == {"acerto": 2, "abstencao": 2}, removed_score
    results["mutations"] = dict(swapped_homonyms=swapped_score, removed_capture=removed["id"],
                                removed_capture_score=removed_score)
    return results


def native_checks(index, read):
    escape = index["escape.prg", "original"]["native"]
    assert len(escape["capture"]) == 2 and len(escape["frame"]) == 1
    first, reuse = [row for row in escape["resolve"] if row["capture"] == 1]
    assert (first["inserted"], reuse["inserted"]) == (1, 0)
    assert first["expression"] != reuse["expression"] and first["local"] == reuse["local"]
    for profile in ("original", "renomeado"):
        siblings = index["siblings.prg", profile]["native"]
        a, b = siblings["capture"]
        assert a["frame"] != b["frame"] and a["declaration"] == b["declaration"]
        assert all(row["parent"] == 0 for row in siblings["frame"])
        left, right = siblings["parameter"]
        assert left["id"] != right["id"] and left["block"] != right["block"]
        assert [row["origin"]["lexer_name"] for row in (left, right)] == [
            "SAME" if profile == "original" else "ARG1", "SAME"]
        static, = [row for row in siblings["resolve"] if row["static"]]
        assert static["scope"] == 48 and not static["capture"]
    nested = index["nested.prg", "original"]["native"]
    outer, inner = nested["frame"]
    use, = [row for row in nested["resolve"] if row["capture"]]
    assert use["frame"] == inner["id"] and inner["parent"] == use["holder"] == outer["id"]
    entry, = nested["table"]
    assert entry["frame"] == outer["id"] and entry["capture"] == use["capture"]
    invalid = index["outer-param.prg", "original"]
    error, = [row for row in invalid["native"]["resolve"] if row["errors"]]
    assert error["selected_frame"] != error["frame"] and error["instance"] and not error["capture"]
    raw = read("outer-param.prg", "original")
    parent = locate(invalid, raw, "declarations", (2, 14, 6))
    own = locate(invalid, raw, "declarations", (2, 26, 3))
    refused = locate(invalid, raw, "uses", (2, 32, 6))
    assert parent and own and not parent["eligible"] and not own["eligible"]
    assert refused["selections"] == [error["event"]] and refused["access"] == "?"
    assert invalid["runs"]["A"]["status"] == 1 and "E0005" in invalid["runs"]["A"]["diagnostic"]
    assert not invalid["valid"] and all(row["declaration"] is None for row in invalid["uses"])
    early = index["early.prg", "original"]
    use = locate(early, read("early.prg", "original"), "uses", (2, 20, 3))
    assert early["valid"] and use["declaration"] is None and use["access"] == "?"
    assert early["multiplicity"]["auxiliary_without_expression"] == 2
    assert early["multiplicity"]["dispositions"] == {
        "rewind": 1, "stop": 1}, early["multiplicity"]
    return dict(nested_native_table=entry, outer_parameter_diagnostic=invalid["runs"]["A"]["diagnostic"],
                early_abstention=use["reason"])


def regressions(index, read, upstream08_unit):
    result = {}
    for profile in ("original", "sem-undoc"):
        case = index[ALERT, profile]
        raw = read(ALERT, profile)
        access = audit_access(case, raw, ALERT_REFERENCE)
        assert all(row["binding_matches"] and row["access_matches"] for row in access)
        static = audit_statics(case, raw, ALERT_STATIC)
        if profile == "original":
            assert static["bindings"] == {"acerto": 7} and static["access_matches"] == 7 and not static["extras"]
        else:
            sites = [ALERT_STATIC[0][0], *((line, col, 10) for _, line, col, _ in ALERT_STATIC[0][2])]
            assert not {site[0] for site in sites} & set(case["pp_primary_lines"])
            assert "__NONOALERT" not in owners(case).values()
        result[profile] = dict(static=static["bindings"], access=[row["expected_access"] for row in access],
                               absent_pp_lines=profile == "sem-undoc")
    slots = index["slots.prg", "original"]
    # O gabarito herdado usa IDs numéricos de declaração.
    view = deepcopy(slots)
    for row in view["declarations"]:
        row["id"] = int(row["id"])
    for row in view["uses"]:
        if row["declaration"]:
            row["declaration"] = int(row["declaration"])
    score = grade(view, [(owner, *items) for owner, items in SLOTS.items()])
    assert not score["extra_use_sequences"] and all(value == {"acerto": 5} for value in score["counts"].values())
    write, read_use = view["uses"][:2]
    assert write["sequence"] != read_use["sequence"]
    assert write["fused_evidence"] == read_use["fused_evidence"] and len(write["fused_evidence"]) == 1
    control = regression(index[upstream08_unit, "original"])
    return dict(alert=result, fusion=dict(sequences=[write["sequence"], read_use["sequence"]],
                                         evidence=write["fused_evidence"], scores=score["counts"]),
                composite=control)


def check_queries(data):
    base = query(data, DBEDIT, "original", None, "block-line", 97)
    assert len(base["blocks"]) == 1 and len(base["uses"]) == 2 and len(base["captures"]) == 1
    occurrence = query(data, DBEDIT, "original", base["revision"], "at", 97, 52)
    declaration = occurrence["matches"][0]["declaration"]
    uses = query(data, DBEDIT, "original", base["revision"], "uses", declaration)
    assert len(uses["inside"]) == 1 and uses["outside"]
    damaged = deepcopy(data)
    victim = next(row for row in damaged["cases"] if row["unit"] == DBEDIT)
    victim["native"]["capture"].pop()
    checks = {
        "perfil": query(data, DBEDIT, "ausente", None, "block", 1)["reason"],
        "revisao": query(data, DBEDIT, "original", "0" * 64, "block", 1)["reason"],
        "remocao": query(damaged, DBEDIT, "original", None, "block", 1)["reason"],
        "invalida": query(data, "outer-param.prg", "original", None, "block", 1)["reason"],
    }
    assert checks == {"perfil": "perfil_ausente", "revisao": "revisao_errada",
                      "remocao": "dados_incompletos_ou_evento_removido",
                      "invalida": "unidade_invalida_ou_sem_paridade"}
    assert all(row["integrity"] == seal(row) for row in data["cases"])
    return checks
