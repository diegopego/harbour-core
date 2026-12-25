"""Compare the observer with hand-selected bytes and official compiler output."""
from copy import deepcopy

import hashlib
import json
from pathlib import Path

from declarations import assess, registration_digest

SOURCE = Path(__file__).resolve().parent / "fixtures"
ALERT = "src/rtl/alert.prg"


def read_json(path):
    return json.loads(path.read_bytes())


def interval(path, line, column, spelling):
    raw = path.read_bytes()
    position = sum(len(row) for row in raw.splitlines(keepends=True)[:line - 1]) + column - 1
    end = position + len(spelling)
    assert raw[position:end] == spelling.encode(), (path.name, line, column, spelling)
    return [position, end]


def physical_mismatches(expected, row, add, cwd):
    received, registered, kind, scope, path, line, column, name, classification = expected
    coordinates = interval(cwd / path, line, column, name)
    observed = row["origin"] or {}
    return [field for field, actual, wanted in (
        ("registered_name", row["registered_name"], registered),
        ("received_name", add["received_name"], received),
        ("type", row["type"], kind),
        ("input_scope", add["input_scope"], scope),
        ("function_scope", row["function_scope"], scope),
        ("symbol_scope", row["symbol_scope"] & 0x020B, scope | 0x0200),
        ("path", observed.get("path"), path),
        ("range", observed.get("range"), coordinates),
        ("class", observed.get("class"), classification),
        ("physical_name", observed.get("physical_name"), name),
        ("sha256", observed.get("sha256"), hashlib.sha256((cwd / path).read_bytes()).hexdigest()),
        ("native_sequence", (row["pp"] or {}).get("sequence"), add["sequence"]),
    ) if actual != wanted]


def physical_oracle(captured, folder, root):
    expected = read_json(SOURCE / "gabarito.json")
    for case, _ in captured:
        key = case["unit"] + "/" + case["profile"]
        if key not in expected:
            case["oracle"] = {"checked": 0, "errors": None}
            continue
        plan = expected[key]
        if isinstance(plan, str):
            plan = expected[plan]
        rows = [row for row in case["registrations"] if not row["synthetic"] and row["accepted"]]
        added = {row["id"]: row for row in case["function_adds"]}
        errors = []
        cwd = root if case["working_directory"] == "checkout" else SOURCE
        if case["profile"] in ("edita-prg", "edita-ch"):
            cwd = folder / case["profile"]
        for wanted, row in zip(plan, rows):
            fields = physical_mismatches(wanted, row, added[row["add_id"]], cwd)
            if fields:
                errors.append({"name": wanted[1], "mismatches": fields})
        if len(plan) != len(rows):
            errors.append({"expected": len(plan), "actual": len(rows)})
        case["oracle"] = {"checked": len(plan), "errors": len(errors), "details": errors}
        assert not errors, (key, errors)


def direct_controls(case, capture):
    _, physical, lex, _ = capture

    def at(line, column, spelling):
        span = interval(SOURCE / "direct.prg", line, column, spelling)
        return next(row for row in physical if row["origin"] and row["origin"]["range"] == span)

    declaration = case["registrations"][1]
    add = next(row for row in case["function_adds"] if row["id"] == declaration["add_id"])
    expected = read_json(SOURCE / "gabarito.json")["direct.prg/direto"][1]
    calls = []
    for line, col, spelling in ((2, 4, "MiXeD"), (7, 14, "mixed"), (12, 4, "Mixed")):
        token = at(line, col, spelling)
        assert lex[token["seq"]]["lexer_name"] == declaration["pp"]["lexer_name"] == "MIXED"
        forgery = {**declaration, "pp": {**declaration["pp"], "sequence": token["seq"]},
                   "origin": {**declaration["origin"], **token["origin"], "physical_name": token["value"]}}
        mismatches = physical_mismatches(expected, forgery, add, SOURCE)
        assert {"range", "native_sequence"} <= set(mismatches)
        assert token["seq"] not in {row["pp"]["sequence"] for row in case["registrations"]}
        calls.append({"sequence": token["seq"], "range": token["origin"]["range"],
                      "same_lexer_name": True, "mismatches_if_substituted": mismatches})
    auxiliary = at(11, 8, "PROCEDURE")
    assert auxiliary["seq"] not in lex
    assert add["latest_parser_delivery"]["lexer_token"] == ord("(")
    assert add["latest_parser_delivery"]["sequence"] > add["sequence"]
    assert not case["registrations"][3]["pp"]["ordinary_identifier"]
    return {"declaration_sequence": add["sequence"], "same_name_calls": calls,
            "lookahead": add["latest_parser_delivery"],
            "auxiliary_STATIC_PROCEDURE": {"sequence": auxiliary["seq"], "delivered_to_parser": False}}


def edit_control(cases, folder, profile, old_name, new_name):
    base, (base_pp, _, _, base_channels) = cases["traduzido"]
    edited, (edited_pp, _, _, edited_channels) = cases[profile]
    before = next(row for row in base["registrations"] if row["registered_name"] == old_name)
    after = next(row for row in edited["registrations"] if row["registered_name"] == new_name)
    preserved = next(row for row in base["registrations"] if row != before)
    assert preserved in edited["registrations"]
    assert before["origin"]["range"] == after["origin"]["range"]
    for file in ("translated.prg", "names.ch"):
        pristine = (SOURCE / file).read_bytes()
        edited_bytes = (folder / profile / file).read_bytes()
        if file == before["origin"]["path"]:
            start, stop = before["origin"]["range"]
            assert edited_bytes[:start] == pristine[:start] and edited_bytes[stop:] == pristine[stop:]
            assert edited_bytes[start:stop] == after["origin"]["physical_name"].encode()
        else:
            assert edited_bytes == pristine
    assert before["pp"]["identity"] == after["pp"]["identity"]
    assert len(base_pp) == len(edited_pp)
    changes = [left[0] for left, right in zip(base_pp, edited_pp) if left != right]
    assert changes == [before["pp"]["sequence"]] == [after["pp"]["sequence"]]
    for channels, name in ((base_channels, old_name), (edited_channels, new_name)):
        assert f"HB_FUNC( {name} )".encode() in channels["c"]
    assert f"HB_FUNC( {old_name} )".encode() not in edited_channels["c"]
    assert base_channels["c"] != edited_channels["c"]
    return {"changed_sequence": changes[0], "unchanged_pp_returns": len(base_pp) - 1,
            "preserved_registered_name": preserved["registered_name"],
            "old_registered_name": old_name, "new_registered_name": new_name,
            "official_C_changed": True}


def query_controls(captured):
    data = {"schema": 1, "cases": [case for case, _ in captured]}
    original = data["cases"][0]
    answer = assess(data, ALERT, "original", "name", "Alert")
    origin = answer["registration"]["origin"]
    assert assess(data, ALERT, "original", "inverse", origin["path"], origin["sha256"],
                  *origin["range"])["registrations"][0]["id"] == answer["registration"]["id"]
    assert assess(data, ALERT, "original", "list")["status"] == "vinculos"
    assert assess(data, ALERT, "original", "origin", 1)["registration"] == answer["registration"]
    omitted = deepcopy(original)
    omitted["registrations"].pop()
    ambiguous = deepcopy(original)
    ambiguous["registrations"].append({**answer["registration"], "id": 55})
    ambiguous["registration_sha256"] = registration_digest(ambiguous)
    checks = {
        "nome_ambiguo": assess({"schema": 1, "cases": [ambiguous]}, ALERT, "original", "name", "Alert"),
        "dados_incompletos": assess({"schema": 1, "cases": [omitted]}, ALERT, "original", "list"),
        "unidade_ou_perfil_ausente": assess(data, ALERT, "ausente", "list"),
        "raiz_sem_coordenada_fisica": assess(data, "option.prg", "opcao", "origin", 1),
        "falha_de_compilacao": assess(data, "duplicate.prg", "duplicado", "list"),
        "revisao_errada": assess(data, ALERT, "original", "inverse", origin["path"], "0" * 64,
                                  *origin["range"]),
        "registro_implicito_sem_identname": assess(data, ALERT, "original", "origin", 4),
    }
    assert {key: reply["reason"] for key, reply in checks.items()} == {key: key for key in checks}
    return {key: reply["status"] for key, reply in checks.items()}


def evaluate(captured, folder, old):
    physical_oracle(captured, folder, old.ROOT)
    profiles = {case["profile"]: (case, capture) for case, capture in captured
                if case["profile"] != "original"}
    original, (_, _, _, alert_a) = next(pair for pair in captured if
                                         (pair[0]["unit"], pair[0]["profile"]) == (ALERT, "original"))
    enabled, (_, _, _, alert_d) = profiles["clp-undoc"]
    disabled, (_, _, _, alert_u) = profiles["sem-clp-undoc"]
    assert all(case["valid"] for case in (original, enabled, disabled))
    assert alert_a == alert_d
    assert original["registrations"] == enabled["registrations"]
    assert b"PROCEDURE __NoNoAlert" in alert_a["ppo"] and b"PROCEDURE __NoNoAlert" not in alert_u["ppo"]
    assert b"HB_FUNC( __NONOALERT )" in alert_a["c"] and b"HB_FUNC( __NONOALERT )" not in alert_u["c"]
    assert b"s_lNoAlert" in alert_a["ppo"] and b"s_lNoAlert" not in alert_u["ppo"]
    assert original["counts"]["sinteticos"] == 1 and disabled["counts"]["sinteticos"] == 0
    original["oracle"]["branch_checked"] = enabled["oracle"]["branch_checked"] = "definido"
    disabled["oracle"]["branch_checked"] = "indefinido"

    duplicate, _ = profiles["duplicado"]
    assert duplicate["status"] == 1 and duplicate["parity"] and not duplicate["valid"]
    assert "E0002" in duplicate["runs"]["A"]["stderr_diagnostic"]
    assert duplicate["runs"]["A"]["channels"]["c"] is None
    assert [(row["candidate_name"], row["type"], row["registered_name"], row["accepted"])
            for row in duplicate["registrations"]] == [
                ("REPEATNAME", "FUNCTION", "REPEATNAME", True),
                ("REPEATNAME", "PROCEDURE", None, False),
            ]
    assert all(row["origin"] is None and row["pp"] is None for row in duplicate["registrations"])
    duplicate["oracle"] = {"checked": 2, "errors": 0, "scope": "registro_observado"}

    for label, site in (("implicito", "function-add"), ("promovido", "file-statement")):
        case, _ = profiles[label]
        row, = case["registrations"]
        assert case["valid"] and row["accepted"] and row["synthetic"]
        assert row["site"] == site and row["type"] == "PROCEDURE" and row["registered_name"] == "IMPLICIT"
        assert row["pp"] is None and row["origin"] is None
        case["oracle"] = {"checked": 1, "errors": 0, "scope": "registro_sintetico"}
    option, _ = profiles["opcao"]
    opt, = option["registrations"]
    assert option["valid"] and opt["origin"] is None and opt["pp"]["value"] == "FromOption"
    assert opt["registered_name"] == "FROMOPTION" and opt["reason"] == "raiz_sem_coordenada_fisica"
    option["oracle"] = {"checked": 1, "errors": 0, "scope": "registro_e_pp"}

    previous = read_json(old.LAB / "results/observations.json")["profiles"]["original"]
    real, (_, _, _, real_a) = next(pair for pair in captured if pair[0]["unit"] == old.REAL)
    assert real["valid"]
    assert all(real["runs"]["A"][key] == previous["runs"]["A"][key] for key in ("status", "channels"))
    assert real["returns"] == previous["returns"]["C"] and real["queries"] == previous["queries"]
    first, generated, *_ = real["registrations"]
    assert first["origin"]["range"] == [2652, 2661]
    assert b"FUNCTION HBGetList_ReadModal" in real_a["ppo"]
    assert generated["pp"]["value"] == "HBGetList_ReadModal" and generated["origin"] is None

    return {
        "direct": direct_controls(*profiles["direto"]),
        "edits": {label: edit_control(profiles, folder, label, before, after)
                  for label, before, after in (("edita-prg", "ARGNAME", "NEWNAME"),
                                               ("edita-ch", "LITNAME", "ALTNAME"))},
        "alert": {"original_branch": "definido", "define_redundant": True,
                  "undef_branch": "indefinido", "tested_in": ["PPO", "C", "registro"]},
        "tgetlist": {"same_as_06": ["status", "stdout", "stderr", "ppo", "ppt", "c", "retornos", "consultas"],
                     "example_from_pp": {"value": generated["pp"]["value"],
                                         "sequence": generated["pp"]["sequence"],
                                         "origin_reason": generated["reason"]}},
        "query_abstentions": query_controls(captured),
    }
