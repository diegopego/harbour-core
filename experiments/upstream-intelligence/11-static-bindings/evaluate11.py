"""Gabarito físico independente do coletor."""
from collections import Counter
from copy import deepcopy
import json

from evaluate09 import ALERT, coordinates, grade, owners
from hbstatic import query

ALERT_UNIT = "src/rtl/alert.prg"
MODULE = "módulo"
ALERT_STATIC = [
    ((25, 8, 10), MODULE, [("ALERT", 37, 7, "R"), ("ALERT", 38, 7, "W"), ("ALERT", 41, 7, "R"),
                          ("HB_ALERT", 95, 7, "R"), ("HB_ALERT", 96, 7, "W"), ("HB_ALERT", 99, 7, "R"),
                          ("__NONOALERT", 159, 4, "W")]),
]
FIXTURE_STATIC = [
    ((1, 8, 6), MODULE, [("UP11_A", 5, 4, "W"), ("UP11_A", 5, 14, "R"), ("UP11_A", 7, 13, "R"),
                         ("UP11_B", 11, 4, "W"), ("UP11_B", 11, 14, "R"), ("UP11_B", 13, 13, "R"),
                         ("UP11_RESET", 16, 4, "W")]),
    ((4, 11, 5), "UP11_A", [("UP11_A", 6, 4, "W"), ("UP11_A", 6, 13, "R"), ("UP11_A", 7, 21, "R")]),
    ((10, 11, 5), "UP11_B", [("UP11_B", 12, 4, "W"), ("UP11_B", 12, 13, "R"), ("UP11_B", 13, 21, "R")]),
]
ALERT_REFERENCE = [
    ((113, 10, 8), (87, 10, 8), "RW"),
    ((113, 27, 7), (90, 10, 7), "?"),
    ((113, 79, 7), (90, 10, 7), "R"),
]
OPER = [
    ((2, 4, 1), (1, 21, 1), "W"), ((2, 9, 1), (1, 24, 1), "R"),
    ((3, 4, 1), (1, 21, 1), "W"), ((3, 9, 1), (1, 21, 1), "R"),
    ((4, 4, 1), (1, 21, 1), "RW"), ((4, 25, 1), (1, 24, 1), "?"),
    ((5, 20, 1), (1, 21, 1), "?"), ((6, 11, 1), (1, 21, 1), "R"),
]


def interval(raw, site):
    line, column, size = site
    lines = raw.splitlines(keepends=True)
    assert column > 0 and column + size - 1 <= len(lines[line - 1].rstrip(b"\r\n")), site
    start = sum(map(len, lines[:line - 1])) + column - 1
    return start, start + size


def rename(raw):
    result = bytearray(raw)
    for line, col, before, after in [(4, 11, b"count", b"total"), (6, 4, b"Count", b"Total"),
                                     (6, 13, b"COUNT", b"TOTAL"), (7, 21, b"count", b"total")]:
        start, end = interval(raw, (line, col, 5))
        assert raw[start:end] == before
        result[start:end] = after
    return bytes(result)


def locate(case, raw, collection, site):
    span = interval(raw, site)
    rows = [row for row in case[collection] if coordinates(row, case["unit"]) == (span,)]
    assert len(rows) <= 1, (case["unit"], case["profile"], site, rows)
    return rows[0] if rows else None


def audit_statics(case, raw, oracle):
    function_names = owners(case)
    results, expected_sequences = [], set()
    for site, owner, uses in oracle:
        decl = locate(case, raw, "declarations", site)
        role = "module" if owner == MODULE else "function"
        owner_match = decl and decl["eligible"] and decl["category"] == "STATIC" and (
            decl["owner_kind"] == role and function_names.get(decl["function"], MODULE) == owner)
        uses_results = []
        for use_owner, line, col, access in uses:
            item = locate(case, raw, "uses", (line, col, site[2]))
            if item:
                expected_sequences.add(item["sequence"])
            bound = "falta" if not item else "lacuna" if item["declaration"] is None else (
                "acerto" if owner_match and item["declaration"] == decl["id"]
                and function_names.get(item["function"]) == use_owner else "erro")
            uses_results.append({"line": line, "column": col, "function": use_owner, "expected_access": access,
                                 "binding": bound, "access_matches": bool(item and item["access"] == access),
                                 "observed": item})
        results.append({"site": site, "declaration": decl, "owner_matches": bool(owner_match), "uses": uses_results})
    targets = {entry["declaration"]["id"] for entry in results if entry["declaration"]}
    extras = [row["sequence"] for row in case["uses"]
              if row["declaration"] in targets and row["sequence"] not in expected_sequences]
    return {"groups": results, "extras": extras, "bindings": dict(Counter(
        row["binding"] for entry in results for row in entry["uses"])),
            "access_matches": sum(row["access_matches"] for entry in results for row in entry["uses"])}


def audit_access(case, raw, oracle):
    rows = []
    for site, declaration_site, expected in oracle:
        use = locate(case, raw, "uses", site)
        declaration = locate(case, raw, "declarations", declaration_site)
        rows.append({"site": site, "expected_access": expected,
                     "binding_matches": bool(use and declaration and use["declaration"] == declaration["id"]),
                     "access_matches": bool(use and use["access"] == expected), "observed": use})
    return rows


def assess(cases, baseline, regression):
    index = {(row["unit"], row["profile"]): row for row in cases}
    prior = {(row["unit"], row["profile"]): row for row in baseline}
    from collect11 import LAB, old
    alert_raw = (old.ROOT / ALERT_UNIT).read_bytes()
    fixture = (LAB / "fixtures/statics.prg").read_bytes()
    base_alert = prior[ALERT_UNIT, "original"]
    baseline_statics = [locate(base_alert, alert_raw, "uses", (line, col, 10))
                        for _, line, col, _ in ALERT_STATIC[0][2]]
    assert all(row and row["declaration"] is None for row in baseline_statics)
    old_line = [locate(base_alert, alert_raw, "uses", site) for site, _, _ in ALERT_REFERENCE]
    assert [row["access"] for row in old_line] == ["?", "?", "R"]
    assert regression["alert"]["counts"] == {"binding": {"acerto": 16},
                                           "access": {"acerto": 15, "desconhecido": 1},
                                           "origin": {"acerto": 16}}
    previous = next(row for row in json.loads(
        (LAB.parent / "09-local-bindings/results/observations.json").read_bytes())["cases"]
        if (row["unit"], row["profile"]) == (ALERT_UNIT, "original"))
    assert base_alert["runs"] == previous["runs"] and base_alert["flow_hashes"] == previous["flow_hashes"]

    alert = index[ALERT_UNIT, "original"]
    disabled = index[ALERT_UNIT, "sem-undoc"]
    statics = index["statics.prg", "original"]
    renamed = index["statics.prg", "renomeado"]
    static_scores = {name: audit_statics(case, raw, oracle) for name, case, raw, oracle in (
        ("alert", alert, alert_raw, ALERT_STATIC), ("fixture", statics, fixture, FIXTURE_STATIC),
        ("renamed", renamed, rename(fixture), FIXTURE_STATIC))}
    swapped = deepcopy(statics)
    homonyms = [entry["declaration"]["id"] for entry in static_scores["fixture"]["groups"][1:]]
    swap = dict(zip(homonyms, reversed(homonyms), strict=True))
    for row in swapped["declarations"]:
        row["id"] = swap.get(row["id"], row["id"])
    negative = audit_statics(swapped, fixture, FIXTURE_STATIC)["bindings"]
    assert negative == {"acerto": 7, "erro": 6}, negative

    def structure(case, raw):
        groups = audit_statics(case, raw, FIXTURE_STATIC)["groups"]
        return [(group["site"], (decl := group["declaration"])["owner_kind"],
                 owners(case).get(decl["function"]), decl["position"], decl["base"],
                 [(row["line"], row["column"], row["function"], row["binding"], row["observed"]["access"])
                  for row in group["uses"]])
                for group in groups]

    assert structure(statics, fixture) == structure(renamed, rename(fixture))
    shadow_oracle = [((20, 11, 6), (19, 23, 6), "R")]
    shadow = audit_access(statics, fixture, shadow_oracle)[0]
    renamed_shadow = audit_access(renamed, rename(fixture), shadow_oracle)[0]
    assert all(row["binding_matches"] and row["access_matches"] for row in (shadow, renamed_shadow))
    for case, expected in ((statics, 3), (renamed, 3), (alert, 0)):
        initializers = [item for row in case["declarations"] for item in row.get("initialization", [])]
        assert len(initializers) == expected and all(item["tied"] and item["synthetic_function"]
                                                      for item in initializers), initializers

    missing_sites = [(25, 8, 10), *((line, col, 10) for _, line, col, _ in ALERT_STATIC[0][2])]
    assert not any(locate(disabled, alert_raw, kind, site) for site in missing_sites
                   for kind in ("uses", "declarations"))
    assert "__NONOALERT" not in owners(disabled).values()
    target_lines = {line for line, _, _ in missing_sites}
    assert target_lines <= set(alert["pp_primary_lines"])
    assert not target_lines & set(disabled["pp_primary_lines"])

    access = {profile: audit_access(case, alert_raw, ALERT_REFERENCE)
              for profile, case in [("original", alert), ("sem-undoc", disabled)]}
    access["fixture"] = audit_access(index["oper.prg", "original"],
                                    (LAB / "fixtures/oper.prg").read_bytes(), OPER)
    for case in (alert, disabled, statics, renamed, index["oper.prg", "original"]):
        for row in case["without_consumption"]:
            assert row["access"] == "?" and row["access_gap"] == "referencia_sem_consumo_comprovado"
    alert_locals = grade(alert, ALERT)
    assert alert_locals["counts"]["binding"] == {"acerto": 16}

    revision = alert["files"][ALERT_UNIT]["sha256"]
    original_data = {"cases": cases}
    damaged = deepcopy(alert)
    next(row for row in damaged["uses"] if row["events"])["events"].pop()
    checks = {
        "revisao": query(original_data, ALERT_UNIT, "original", "line", ALERT_UNIT, "0" * 64, 113)["reason"],
        "omissao": query({"cases": [damaged]}, ALERT_UNIT, "original", "line", ALERT_UNIT, revision, 113)["reason"],
        "invalida": query(original_data, "invalid.prg", "original", "use", 1)["reason"],
    }
    assert checks == {"revisao": "revisao_errada", "omissao": "dados_incompletos_ou_evento_removido",
                      "invalida": "unidade_invalida_ou_sem_paridade"}
    return {"baseline_alert": {"unlinked_static_uses": baseline_statics, "line_113": old_line},
            "static": static_scores, "access": access, "swap": negative, "shadow": shadow,
            "renamed_structure_equal": True, "disabled_pp_lines_verified": True, "query_controls": checks,
            "alert_previous_bindings": alert_locals, "up09_controls": regression}


def runtime(old, fixture, renamed):
    results = {}
    for name, directory in (("original", fixture), ("renomeado", renamed)):
        objects = directory / "objects"
        objects.mkdir()
        old.run([old.ROOT / "bin/linux/gcc/hbmk2", "driver.prg", "statics.prg", "-quiet",
                 "-gtstd", "-workdir=" + str(objects), "-oruntime"], directory)
        result = old.run([directory / "runtime"], directory)
        assert result.stdout == b"11,2;13,110;14,3;12,120;77", result.stdout
        results[name] = {"status": result.returncode, "stdout": result.stdout.decode()}
    return results
