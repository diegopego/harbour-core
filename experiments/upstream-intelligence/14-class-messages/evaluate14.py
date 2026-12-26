"""Confira coordenadas manuais e refute associações alteradas."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256

from bindings12 import attach
from evaluate12 import assess
from evaluate09 import regression
from hbmsg import contains, query
from relations import physical, project

TGETLIST = "src/rtl/tgetlist.prg"
DBEDIT = "src/rtl/dbedit.prg"
SET = "_NPOS", "atribuicao", 1
GET = "NPOS", "leitura", 0
NESTED = [(206, 9, "nPos", SET), (206, 19, "Settle", ("SETTLE", "invocacao", 1)),
          (206, 29, "nPos", GET)]
DISPATCH = [(8, 13, "Value", ("VALUE", "invocacao", 0)), (27, 13, "Value", ("VALUE", "invocacao", 0))]
SITES = {
    ("minimal.prg", "original"): [(16, 6, "nPos", SET), (16, 16, "Step", ("STEP", "invocacao", 1)),
                                  (16, 24, "nPos", GET)],
    ("dispatch.prg", "original"): DISPATCH,
    ("dispatch.prg", "editado"): DISPATCH,
    ("kinds.prg", "original"): [(6, 49, "Target", ("TARGET", "invocacao", 0)),
                                (2, 39, "Target", ("TARGET", "invocacao", 0))],
    (TGETLIST, "original"): [(163, 6, "nPos", SET), (163, 16, "Settle", ("SETTLE", "invocacao", 2)), *NESTED],
    (TGETLIST, "sem-c53"): [(184, 6, "nPos", SET), (184, 16, "Settle", ("SETTLE", "invocacao", 1)), *NESTED],
    (DBEDIT, "original"): [(97, 12, "skipBlock", ("_SKIPBLOCK", "atribuicao", 1))],
}


def check_sites(case):
    unit, profile = case["unit"], case["profile"]
    oracle = SITES[unit, profile]
    counts = dict.fromkeys(("acerto", "erro", "extra", "falta", "abstencao"), 0)
    checked = []
    for line, col, spelling, expected in oracle:
        matches = [m for m in case["messages"] if contains(m["origin"], unit, line, col)]
        if not matches:
            status = "falta"
        elif len(matches) > 1:
            status = "erro"
            counts["extra"] += len(matches) - 1
        else:
            msg, = matches
            confirmed = [op for op in msg["operations"] if op["confirmed"]]
            actual = [(op["symbol"]["name"], op["role"], op["count"]) for op in confirmed if op["symbol"]]
            status = ("abstencao" if not confirmed else "acerto"
                      if actual == [expected] and msg["physical_spelling"] == [spelling] else "erro")
        counts[status] += 1
        checked.append(dict(line=line, column=col, state=status, expressions=[m["expression"] for m in matches]))
    assert counts["acerto"] == len(oracle), (unit, profile, counts, checked)
    lines = {line for line, _, _, _ in oracle}
    expected_ids = {expr for row in checked for expr in row["expressions"]}
    extras = [m["expression"] for m in case["messages"] if m["expression"] not in expected_ids
              and any(site["line"] in lines for site in physical(m["origin"], unit))]
    counts["extra"] += len(extras)
    assert not extras, (unit, profile, extras)
    return dict(counts=counts, sites=checked)


def at(rows, unit, line, column):
    found, = [row for row in rows if contains(row["origin"], unit, line, column)]
    return found


def nested(case, line, cols):
    left, method, right = [at(case["messages"], case["unit"], line, c) for c in cols]
    ops = [m["operations"][0] for m in (left, method, right)]
    assert ops[2]["id"] < ops[1]["id"] < ops[0]["id"]
    assert ops[0]["selection"]["event"] < ops[1]["selection"]["event"] < ops[2]["selection"]["event"]
    receivers = [op["receiver"] for op in ops]
    assert len({r["expression"] for r in receivers}) == 3
    assert all(r["kind"] == "self_abreviado" for r in receivers)
    assert all(m["lexical_class"] for m in (left, method, right))
    assert ops[0]["selection"]["setter"] and not any(op["selection"]["setter"] for op in ops[1:])
    assert ops[0]["arguments"][0]["expression"] == method["expression"]
    assert ops[1]["arguments"][0]["expression"] == right["expression"]
    return dict(physical=[m["expression"] for m in (left, method, right)],
                operation_order=[op["id"] for op in reversed(ops)],
                receivers=[r["expression"] for r in receivers])


def dbedit_control(native, case, raw):
    attach(native)
    report = assess(native, raw)
    assert report["bindings"] == {"acerto": len(report["uses"])} and not report["extra_block_uses"], report
    skipped = at(case["direct_calls"], DBEDIT, 97, 36)
    declaration = next(f for f in case["functions"] if f["id"] == skipped["declaration"])
    assert contains(declaration["origin"], DBEDIT, 367, 17) and skipped["block"]
    ids = {r["expression"] for r in report["uses"] if r["site"][0] == 97}
    block = next(r for r in native["native"]["block"] if r["id"] == skipped["block"])
    outer = at(case["messages"], DBEDIT, 97, 12)
    assert not outer["operations"][0]["block"]
    return dict(call=skipped, target=declaration, block=block,
                arguments=[row for row in native["uses"] if row["id"] in ids],
                capture_table=[row for row in native["native"]["table"] if row["frame"] == skipped["frame"]],
                inherited_evaluation=report)


def mutations(data, inputs, dispatch):
    key = ("dispatch.prg", "original")
    native, msg, calls, pos = inputs[key]
    left, right = [next(m for m in dispatch["installations"] if m["method"] == "Value" and
                        m["class_owner"] == next(c["owner"] for c in dispatch["classes"] if c["name"] == name))
                   for name in ("LeftBox", "RightBox")]
    swapped = deepcopy(msg)
    one, two = [next(a for a in swapped["argument"] if a["operation"] == row["operation"] and a["index"] == 2)
                for row in (left, right)]
    one["call"], two["call"] = two["call"], one["call"]
    altered = project(native, swapped, calls, pos)
    affected = [m for m in altered["installations"] if m["operation"] in (left["operation"], right["operation"])]
    assert len(affected) == 2 and all(m["state"] == "cadeia_insuficiente" for m in affected)
    removed = deepcopy(msg)
    removed["argument"] = [a for a in removed["argument"] if not (a["operation"] == left["operation"] and a["index"] == 2)]
    broken = project(native, removed, calls, pos)
    missing, = [m for m in broken["installations"] if m["operation"] == left["operation"]]
    assert missing["implementation"] is None
    damaged = deepcopy(data)
    victim = next(c for c in damaged["cases"] if (c["unit"], c["profile"]) == key)
    victim["installations"].remove(next(m for m in victim["installations"] if m["operation"] == left["operation"]))
    reasons = dict(
        incompatible_revision=query(data, *key, "0"*64, "at", 8, 13, None)["reason"],
        missing_profile=query(data, key[0], "ausente", None, "at", 8, 13, None)["reason"],
        missing_edge=query(damaged, *key, None, "method", "LeftBox", "Value")["reason"],
        invalid_unit=query(data, "invalid.prg", "original", None, "at", 2, 6, None)["reason"],
        wrong_homonym_revision=query(data, key[0], "editado", dispatch["revision"], "method", "LeftBox", "Value")["reason"],
    )
    assert reasons == dict(incompatible_revision="revisao_incompativel", missing_profile="perfil_ausente_ou_ambiguo",
                           missing_edge="dados_incompletos_ou_alterados", invalid_unit="unidade_invalida_ou_sem_paridade",
                           wrong_homonym_revision="revisao_incompativel"), reasons
    return dict(swapped=[m["state"] for m in affected], removed=missing["state"], cli=reasons)


def evaluate(data, inputs):
    cases = {(c["unit"], c["profile"]): c for c in data["cases"]}
    for key, case in cases.items():
        assert all(all(check.values()) for check in case["parity"].values()), (key, case["parity"])
        assert all(case["B_equals_C"].values()), (key, case["B_equals_C"])
        assert case["valid"] == (case["unit"] != "invalid.prg"), (key, case["runs"]["A"])
        assert all(row["dynamic_target"] is None for row in case["messages"])
    scores = {" ".join(key): check_sites(cases[key]) for key in SITES}
    real, alternate = [cases[TGETLIST, p] for p in ("original", "sem-c53")]
    for case, inactive in [(real, 184), (alternate, 163)]:
        assert not any(contains(m["origin"], TGETLIST, inactive, None) for m in case["messages"])
    installation = query(data, TGETLIST, "original", None, "method", "HBGetList", "Settle")
    assert installation["status"] == "observado", installation
    method, = installation["methods"]
    definition, = installation["implementations"]
    for origin in (method["reference"]["origin"], definition["origin"]):
        assert contains(origin, TGETLIST, 71, 14) and contains(origin, TGETLIST, 82, 11)
        assert not contains(origin, TGETLIST, 656, None)
    assert contains(method["selector_argument"]["origin"], TGETLIST, 82, 11)
    assert definition["origin"]["last_expansion"]["path"] == TGETLIST
    assert definition["origin"]["last_expansion"]["line"] == 656
    member, = [m for m in real["data_members"] if contains(m["argument"]["origin"], TGETLIST, 136, 8)]
    assert member["class_owner"] == installation["class_construction"]["owner"]
    assert bytes.fromhex(member["argument"]["value"]) == b"nPos"
    modal = regression(inputs[TGETLIST, "original"][0])["composite"]["id"]
    assert at(real["messages"], TGETLIST, 206, 19)["owner"] == modal
    minimal, dispatch, kinds = [cases[name + ".prg", "original"] for name in ("minimal", "dispatch", "kinds")]
    edited = cases["dispatch.prg", "editado"]
    mapped = {}
    for c in (dispatch, edited):
        owners = {}
        for class_name, line in (("LeftBox", 11), ("RightBox", 16), ("ChildBox", 20)):
            found = query(data, c["unit"], c["profile"], None, "method", class_name, "Value")
            assert found["status"] == "observado", found
            m, = found["methods"]
            assert contains(m["selector_argument"]["origin"], c["unit"], line, 11)
            owners[class_name] = m["implementation"]
        assert len(set(owners.values())) == 3
        mapped[c["profile"]] = owners
    assert mapped["original"] == mapped["editado"]
    via_self = at(dispatch["messages"], dispatch["unit"], 27, 13)
    assert via_self["lexical_class"] == next(c["owner"] for c in dispatch["classes"] if c["name"] == "LeftBox")
    direct = at(kinds["direct_calls"], kinds["unit"], 6, 12)
    ref = at(kinds["references"], kinds["unit"], 6, 32)
    callsite, = [m for m in kinds["messages"] if m["source"] == "eval"]
    assert not callsite["physical_spelling"] and callsite["origin"]["sequence"] == 0
    assert contains(callsite["constructor_call"], kinds["unit"], 6, 25)
    assert callsite["operations"][0]["receiver"]["reference"]["expression"] == ref["expression"]
    assert direct["declaration"] == ref["declaration"]
    assert contains(next(f["origin"] for f in kinds["functions"] if f["id"] == ref["declaration"]),
                    kinds["unit"], 9, 17)
    for name, expected in dict(minimal="3", dispatch="LRCC", dispatch_editado="XRCC", kinds="1112MM").items():
        run = data["execution"][name]
        assert run["status"] == 0 and run["stderr"] == {"bytes": 0, "sha256": sha256(b"").hexdigest()}, run
        assert "".join(run["stdout"].split()) == expected, (name, run)
    return dict(scores=scores, inactive_original=184, inactive_without_c53=163,
                nested=dict(minimal=nested(minimal, 16, (6, 16, 24)), tgetlist=nested(real, 206, (9, 19, 29))),
                readmodal_regression=modal, dispatch_implementations=mapped,
                mutations=mutations(data, inputs, dispatch))
