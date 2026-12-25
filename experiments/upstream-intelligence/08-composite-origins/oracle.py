"""Hand-selected source intervals and expected native symbols."""
from copy import deepcopy
import hashlib
import json

from evaluate import interval
from provenance import fragments

MINIMUM = {
    ("ab-c.prg", "minimo"): ("ABC", [(2, 16, "Ab"), (2, 20, "C")]),
    ("a-bc.prg", "fronteira"): ("ABC", [(2, 16, "A"), (2, 19, "bC")]),
    ("ab-c.prg", "esquerda"): ("XBC", [(2, 16, "Xb"), (2, 20, "C")]),
    ("ab-c.prg", "direita"): ("ABD", [(2, 16, "Ab"), (2, 20, "D")]),
}
EXPECTED = {
    **MINIMUM,
    ("three.prg", "separador"): ("A_B_C_D", [(2, 15, "A_b"), (2, 35, "_", "join.ch"), (2, 20, "C_d")]),
    ("three.prg", "esquerda"): ("Z_B_C_D", [(2, 15, "Z_b"), (2, 35, "_", "join.ch"), (2, 20, "C_d")]),
    ("three.prg", "direita"): ("A_B_E_D", [(2, 15, "A_b"), (2, 35, "_", "join.ch"), (2, 20, "E_d")]),
    ("three.prg", "literal"): ("A_BXC_D", [(2, 15, "A_b"), (2, 35, "X", "join.ch"), (2, 20, "C_d")]),
    ("repeat.prg", "repetido"): ("ABAB", [(2, 14, "Ab"), (2, 14, "Ab")]),
    ("copy.prg", "copia-posterior"): ("ABC", [(2, 8, "Ab"), (2, 12, "C")]),
    ("option.prg", "raiz-opcao"): ("ATAIL", [(2, 16, "A"), (None, None, "Tail")]),
    ("direct.prg", "controle"): ("ABC", [(1, 10, "AbC")]),
}


def expected_parts(cwd, unit, selected):
    position = 0
    result = []
    for line, col, value, *path in selected:
        end = position + len(value.encode())
        origin = None
        if line is not None:
            path = path[0] if path else unit
            origin = {"path": path, "range": interval(cwd / path, line, col, value),
                      "sha256": hashlib.sha256((cwd / path).read_bytes()).hexdigest(),
                      "hex": value.encode().hex()}
        result.append({"pp_range": [position, end], "value": value, "origin": origin})
        position = end
    return result


def projection(parts):
    return [{key: part[key] for key in ("pp_range", "value", "origin")} for part in parts]


def verify_basic(samples):
    checked = {}
    minimum_proofs = {}
    official_c = {}
    for cwd, (case, data) in samples:
        key = case["unit"], case["profile"]
        trace, legacy, _, channels, raw_b, raw_c = data
        name, selected = EXPECTED[key]
        assert case["valid"], (key, case["runs"]["A"])
        row, = case["registrations"]
        assert row["type"] == "FUNCTION" and row["registered_name"] == name, (key, row)
        assert row["pp"]["identname"] == name and row["pp"]["lexer_name"] == name
        assert f"HB_FUNC( {name} )".encode() in channels["c"]
        official_c[key] = channels["c"]
        parts = fragments(case["nodes"], row["identity"], row["pp"]["value"].encode())
        wanted = expected_parts(cwd, case["unit"], selected)
        assert projection(parts) == wanted, (key, parts, wanted)
        if key[1] in ("minimo", "fronteira"):
            seq = row["pp"]["sequence"]
            assert legacy.outputs[seq] == 0
            repeatable = lambda raw: [line for line in raw.splitlines() if not line.startswith(b"reuse\t")]
            b_lines, c_lines = map(repeatable, (raw_b, raw_c))
            hook = next(i for i, line in enumerate(c_lines) if line.startswith(b"join-input\t"))
            assert c_lines[:hook] == b_lines[:hook]
            native = [line.decode().split("\t") for line in c_lines[hook:hook + 4]]
            _, left, right, _, _ = native[0]
            assert native[1] == ["rewrite", left] and native[2] == ["free", right]
            assert b_lines[hook:hook + 2] == [f"rewrite\t{left}".encode(), f"free\t{right}".encode()]
            minimum_proofs[key[1]] = {
                "common_events_before_join": hook, "B_ends": [["rewrite", int(left)], ["free", int(right)]],
                "B_return": [seq, legacy.outputs[seq]], "C_return": [seq, trace.outputs[seq]],
                "C_join": native, "fragments": parts,
            }
        if key[1] == "repetido":
            assert parts[0]["root"] == parts[1]["root"]
        if key[1] == "copia-posterior":
            assert case["nodes"][str(row["identity"])]["kind"] == "copy"
            for part in parts:
                assert [case["nodes"][str(node)]["kind"] for node, _ in part["chain"]][-2:] == ["join", "copy"]
        if key[1] == "controle":
            assert row["classification"] == "simples" and trace.joins == 0
        checked["/".join(key)] = {"name": name, "checked": len(wanted), "errors": 0}
    cases = {tuple((case["unit"], case["profile"])): case for _, (case, _) in samples}
    minimum = minimum_proofs["minimo"]["fragments"]
    other = minimum_proofs["fronteira"]["fragments"]
    assert "".join(p["value"] for p in minimum) == "".join(p["value"] for p in other)
    assert projection(minimum) != projection(other)
    forged = deepcopy(minimum)
    forged[0]["origin"], forged[1]["origin"] = forged[1]["origin"], forged[0]["origin"]
    assert projection(forged) != projection(minimum)
    for unit, base in (("ab-c.prg", "minimo"), ("three.prg", "separador")):
        if (unit, base) not in cases:
            continue
        original = official_c[unit, base]
        for profile in ("esquerda", "direita", "literal"):
            if (unit, profile) in cases:
                assert original != official_c[unit, profile]
                old_name = cases[unit, base]["registrations"][0]["registered_name"]
                assert f"HB_FUNC( {old_name} )".encode() not in official_c[unit, profile]
                checked[f"{unit}/{profile}"]["official_C_changed"] = True
    return {"manual": checked, "minimal_lifecycles": minimum_proofs,
            "same_spelling_wrong_boundary_rejected": True, "same_spelling_swapped_roots_rejected": True}


def verify_legacy(legacy, directory):
    published = json.loads((directory / "results/observations.json").read_bytes())
    expected = {(case["unit"], case["profile"]): case for case in published["cases"]}
    for case, _ in legacy:
        reference = expected[case["unit"], case["profile"]]
        for field in ("function_adds", "registrations", "counts", "returns", "queries", "files"):
            assert case[field] == reference[field], (case["unit"], case["profile"], field)
        for field in ("channels", "status"):
            assert case["runs"]["A"][field] == reference["runs"]["A"][field]
    return {"profiles": len(legacy), "physical_oracle": 19}


def verify_nested(case, data, cwd):
    trace, legacy, rows, _, *_ = data
    matches = []
    for seq, kind, value in rows:
        if kind != 21 or value != b"LeftHit":
            continue
        identity = trace.outputs[seq]
        nodes = trace.slice([identity])
        if not any(node["kind"] == "join" for node in nodes.values()):
            continue
        parts = fragments(nodes, identity, value)
        wanted = expected_parts(cwd, case["unit"], [(5, 17, "Left"), (5, 23, "Hit")])
        assert projection(parts) == wanted
        assert all(not row["pp"] or row["pp"]["sequence"] != seq for row in case["registrations"])
        matches.append({"sequence": seq, "old_output": legacy.outputs[seq], "identity": identity,
                        "nodes": nodes, "fragments": parts})
    assert len(matches) == 1
    return matches[0]


def verify_real(cases, cwd, unit):
    evidence = {}
    for profile, class_line, impl_line, count, seq in (
        ("original", 78, 146, 31, 2733), ("sem-c53", 80, 148, 23, 2318),
    ):
        case, = [case for case in cases if (case["unit"], case["profile"]) == (unit, profile)]
        primary, name, *rest = case["registrations"]
        helper = rest.pop()
        assert primary["classification"] == "simples" and helper["classification"] == "sintetica"
        assert name["registered_name"] == "HBGETLIST_READMODAL" and name["pp"]["sequence"] == seq
        assert case["official_excerpt"]["pp_function"] and case["official_excerpt"]["c_registration"]
        assert case["official_excerpt"]["gui_reader_in_C"] == (profile == "original")
        assert len(rest) + 1 == count
        audited = []
        for row in (name, *rest):
            parts = fragments(case["nodes"], row["identity"], row["pp"]["value"].encode())
            assert row["previous_reason"] == "sem_identidade_no_retorno"
            assert row["previous_identity"]["output"] == 0
            assert row["classification"] == "composta_completa" and len(parts) == 3
            joins = {identifier for part in parts for identifier, operand in part["chain"]
                     if operand is not None}
            assert len(joins) == 2
            audited.append({"id": row["id"], "sequence": row["pp"]["sequence"],
                            "joins_validated": sorted(joins), "old_output": 0})
        selected = [(71, 14, "HBGetList"), (128, 74, "_", "include/hbclass.ch"),
                    (class_line, 11, "ReadModal")]
        wanted = expected_parts(cwd, unit, selected)
        parts = fragments(case["nodes"], name["identity"], name["pp"]["value"].encode())
        assert projection(parts) == wanted
        assert impl_line in {case["nodes"][str(node)].get("expansion", {}).get("line")
                             for fragment in parts for node, _ in fragment["chain"]}
        evidence[profile] = {"class_line": class_line, "implementation_line": impl_line,
                             "declarations": audited}
    return evidence


def verify_queries(data):
    from composite import digest, query

    def case(unit, profile):
        return next(case for case in data["cases"] if (case["unit"], case["profile"]) == (unit, profile))

    unit = "src/rtl/tgetlist.prg"
    path = "include/hbclass.ch"
    main = case(unit, "original")
    sha = main["files"][path]["sha256"]
    forward = query(data, unit, "original", "declaration", 2)
    assert forward["status"] == "vinculos"
    start, end = forward["declaration"]["fragments"][1]["origin"]["range"]
    inverse = query(data, unit, "original", "inverse", path, sha, start, end)
    assert inverse["declaration_count"] == inverse["contribution_count"] == 31
    assert all(row["contribution_count"] == 1 for row in inverse["declarations"])

    repeat = case("repeat.prg", "repetido")
    sha_repeat = repeat["files"]["repeat.prg"]["sha256"]
    repeated = query(data, "repeat.prg", "repetido", "inverse", "repeat.prg", sha_repeat, 32, 34)
    assert (repeated["declaration_count"], repeated["contribution_count"]) == (1, 2)

    partial = query(data, "option.prg", "raiz-opcao", "declaration", 1)
    assert partial["reason"] == "parcial"
    known, unknown = partial["declaration"]["fragments"]
    assert known["origin"] and unknown["origin"] is None
    option = case("option.prg", "raiz-opcao")
    miss = query(data, "option.prg", "raiz-opcao", "inverse",
                 "option.prg", option["files"]["option.prg"]["sha256"], 0, 1)
    assert miss["reason"] == "cobertura_fisica_parcial"

    def tampered(change):
        clone = deepcopy(main)
        change(clone)
        stale = query({"schema": 1, "cases": [clone]}, unit, "original", "declaration", 2)
        assert stale["reason"] == "dados_incompletos"
        clone["integrity"] = digest(clone)
        return query({"schema": 1, "cases": [clone]}, unit, "original", "declaration", 2)["reason"]

    target = forward["declaration"]["identity"]
    operand = main["nodes"][str(target)]["operands"][1][0]

    def delete_edge(clone):
        del clone["nodes"][str(operand)]

    def swap_identity(clone):
        clone["registrations"][1]["identity"] = clone["registrations"][2]["identity"]

    checks = {
        "revisao_errada": query(data, unit, "original", "inverse", path, "0" * 64, start, end)["reason"],
        "perfil_ausente": query(data, unit, "ausente", "declaration", 2)["reason"],
        "aresta_removida": tampered(delete_edge),
        "identidade_trocada": tampered(swap_identity),
        "raiz_desconhecida": partial["reason"],
        "inversa_incompleta_sem_vinculo": miss["reason"],
    }
    assert checks == {"revisao_errada": "revisao_errada", "perfil_ausente": "unidade_ou_perfil_ausente",
                      "aresta_removida": "dados_incompletos", "identidade_trocada": "dados_incompletos",
                      "raiz_desconhecida": "parcial", "inversa_incompleta_sem_vinculo": "cobertura_fisica_parcial"}
    return {"controls": checks, "separator": {"path": path, "sha256": sha, "range": [start, end],
                                             "declarations": inverse["declaration_count"],
                                             "contributions": inverse["contribution_count"]},
            "repeat": {"declarations": 1, "contributions": 2}}
