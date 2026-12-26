"""Compare a coleta com o gabarito manual e exercite abstenções."""
from collections import Counter
from copy import deepcopy

from hbc import decode, inverse, physical, stages, use_at

REAL = "src/rtl/alert.prg"
BRIDGE = "bridge.prg"
LOCAL = "local.prg"
LATE = "deferred.prg"
DBEDIT = "src/rtl/dbedit.prg"
GOLD = (
    (REAL, 57, 21, "expressao", "HB_FUN_HB_COLORINDEX", "src/rtl/colorind.c", 49, "alert", "ALERT"),
    (REAL, 80, 11, "expressao", "HB_FUN_HB_GTALERT", "src/rtl/gtfunc.c", 114, "alert", "ALERT"),
    (REAL, 130, 21, "expressao", "HB_FUN_HB_COLORINDEX", "src/rtl/colorind.c", 49, "alert", "HB_ALERT"),
    (REAL, 153, 11, "expressao", "HB_FUN_HB_GTALERT", "src/rtl/gtfunc.c", 114, "alert", "HB_ALERT"),
    (BRIDGE, 2, 21, "referencia", "HB_FUN_BRIDGEPROBE", "provider-a.c", 8, "a", "MAIN"),
    (BRIDGE, 4, 21, "expressao", "HB_FUN_BRIDGEPROBE", "provider-a.c", 8, "a", "MAIN"),
    (BRIDGE, 5, 21, "expressao", "HB_FUN_BRIDGEPROBE", "provider-a.c", 8, "a", "MAIN"),
    (BRIDGE, 2, 21, "referencia", "HB_FUN_BRIDGEPROBE", "provider-b.c", 3, "b", "MAIN"),
    (BRIDGE, 4, 21, "expressao", "HB_FUN_BRIDGEPROBE", "provider-b.c", 3, "b", "MAIN"),
    (BRIDGE, 5, 21, "expressao", "HB_FUN_BRIDGEPROBE", "provider-b.c", 3, "b", "MAIN"),
)


def evaluate(data):
    gold = []
    for unit, line, col, kind, symbol, source, definition_line, build, owner in GOLD:
        item = use_at(data, unit, "original", line, col, build)
        expected = dict(unit=unit, position=[line, col], build=build, kind=kind, symbol=symbol,
                        source=source, line=definition_line, owner=owner)
        verdicts = {}
        if item["status"] != "observada":
            verdicts = {stage: "omissao" for stage in ("ocorrencia", "tabela", "elf", "definicao", "link")}
        else:
            use = item["occurrence"]
            selected = item["selection"]
            verdicts["ocorrencia"] = ("acerto" if use["kind"] == kind and
                use.get("owner_function", {}).get("name") == owner and use["final"]["has_function"] == 0 else "erro")
            verdicts["tabela"] = ("abstencao" if item["generated"].get("status") else
                                   "acerto" if item["generated"]["c_symbol"] == symbol else "erro")
            verdicts["elf"] = ("abstencao" if item["elf"].get("status") else
                                 "acerto" if item["elf"]["symbol"]["name"] == symbol else "erro")
            found = [d for d in item["candidates"] if d["source"].endswith(source)
                     and d["invocation"]["line"] == definition_line]
            verdicts["definicao"] = "acerto" if len(found) == 1 else "abstencao" if not found else "extra"
            verdicts["link"] = ("abstencao" if selected["status"] != "demonstrada" else
                                "acerto" if selected["definition"] in found else "erro")
        gold.append(dict(expected=expected, verdicts=verdicts, evidence=item["status"] if item["status"] != "observada"
                         else dict(pp=item["occurrence"]["origin"]["sequence"], expression=item["occurrence"]["expression"],
                                   op=[o["operation"] for o in item["occurrence"]["operations"]],
                                   slot=item["generated"].get("slot"), c_line=item["generated"].get("line"),
                                   relocation=item["elf"].get("relocation"), selection=item["selection"].get("evidence"),
                                   reason=item["selection"].get("reason"))))
    stages_count = {}
    for stage in gold[0]["verdicts"]:
        counts = Counter(dict.fromkeys(("acerto", "erro", "extra", "omissao", "desconhecido", "abstencao"), 0))
        counts.update(row["verdicts"][stage] for row in gold)
        stages_count[stage] = dict(counts)

    cases = {case["unit"]: case for case in data["cases"]}
    a, b, missing, deferred, real = (data["links"][key] for key in ("a", "b", "ausente", "adiada", "alert"))
    for outcome, sentinel in ((a, 151), (b, 252)):
        assert outcome["status"] == outcome["execution"]["status"] == 0, outcome
        assert outcome["execution"]["stdout"] == f"{sentinel}/{sentinel}/S/909\n", outcome
        assert "execution" not in real
    assert a["input_objects"] == b["input_objects"] == missing["input_objects"]
    assert missing["status"] and any("undefined reference" in line and "HB_FUN_BRIDGEPROBE" in line
                                     for line in missing["trace"]), missing
    assert real["status"] == 0 and not real["core_shadow"], real
    assert deferred["status"] == 0 and "execution" not in deferred, deferred
    shared = [row["evidence"]["relocation"] for row in gold if row["expected"]["unit"] == BRIDGE]
    assert shared.count(shared[0]) == 6 and shared[0], shared

    local = use_at(data, LOCAL, "original", 2, 11, "a")
    assert local["occurrence"]["local_declaration"]["origin"]["fragments"][0]["origin"]["line"] == 4
    assert local["elf"]["symbol"]["bind"] == "LOCAL" and local["candidates"] == []
    assert local["selection"]["reason"] == "sem_referencia_elf_externa"
    late = use_at(data, LATE, "original", 4, 12, "adiada")
    assert late["occurrence"]["kind"] == "referencia" and "HB_FS_DEFERRED" in late["generated"]["generated"], late
    assert late["generated"]["c_symbol"] is None and late["selection"]["reason"] == "sem_referencia_elf_externa", late

    no_map = deepcopy(data["links"]["alert"])
    no_map["map_present"] = False
    mutant = dict(data, links=dict(data["links"], alert=no_map))
    original = use_at(data, REAL, "original", 57, 21, "alert")
    partial = use_at(mutant, REAL, "original", 57, 21, "alert")
    assert partial["selection"]["reason"] == "mapa_ausente"
    assert all(original[key] == partial[key] for key in ("occurrence", "generated", "elf", "candidates"))
    switched = deepcopy(a)
    switched["selected"] = deepcopy(b["selected"])
    mutant = dict(data, links=dict(data["links"], a=switched))
    swap = use_at(mutant, BRIDGE, "original", 2, 21, "a")
    assert swap["selection"]["reason"] in ("rastreio_inconsistente", "contribuicao_do_mapa_inconsistente"), swap

    controls = {
        "perfil": use_at(data, REAL, "inexistente", 57, 21)["reason"],
        "revisao": use_at(data, REAL, "original", 57, 21, revision="divergente")["reason"],
        "unidade": use_at(data, "inexistente.prg", "original", 1, 1)["reason"],
        "invalida": use_at(data, "invalid.prg", "original", 1, 1)["reason"],
        "mapa": partial["selection"]["reason"],
        "troca": swap["selection"]["reason"],
        "sem_provedor": use_at(data, BRIDGE, "original", 2, 21, "ausente")["selection"]["reason"],
        "deferida": late["selection"]["reason"],
        "local": local["selection"]["reason"],
    }
    try:
        decode(b"{}", "0" * 64)
    except ValueError as error:
        controls["integridade"] = str(error)
    assert controls == dict(perfil="perfil_desconhecido_ou_ambiguo", revisao="revisao_divergente",
                            unidade="unidade_desconhecida", invalida="unidade_invalida", mapa="mapa_ausente",
                            troca="rastreio_inconsistente", sem_provedor="ligacao_sem_executavel",
                            deferida="sem_referencia_elf_externa", local="sem_referencia_elf_externa",
                            integridade="integridade_dos_resultados"), controls

    direct = cases["direct.prg"]["uses"]
    ref, call = [next(u for u in direct if physical(u, "direct.prg", line, col)) for line, col in [(2, 25), (3, 19)]]
    assert (ref["kind"], call["kind"]) == ("referencia", "expressao")
    assert ref["declaration"] == call["declaration"] and call["declaration"]
    msg = [row for row in data["regression"]["messages"]
           if physical(row, "minimal.prg", 5, 6)]
    assert len(msg) == 1 and msg[0]["dynamic_target"] is None and msg[0]["operations"], msg
    assert not any(physical(u, "minimal.prg", 5, 6) for u in cases["minimal.prg"]["uses"])

    inverses = []
    for source, line, build, calls, references in [
        ("src/rtl/colorind.c", 49, "alert", 2, 0),
        ("src/rtl/gtfunc.c", 114, "alert", 2, 0),
        (next(d["source"] for d in data["definitions"] if d["object"] == "provider-a.o"), 8, "a", 2, 1),
    ]:
        answer = inverse(data, source, line, build)
        assert answer["counts"]["chamadas"] == calls and answer["counts"]["referencias"] == references, answer
        assert answer["counts"]["declaracoes_c_gerado"] == 1, answer
        inverses.append(dict(source=source, line=line, build=build, counts=answer["counts"]))

    wrapper = use_at(data, REAL, "original", 80, 11, "alert")["selection"]["definition"]
    internal = next(c for c in wrapper["calls"] if c["name"] == "hb_gtAlert")
    assert internal["site"]["line"] == 116 and internal["relocations"], internal
    a_def = next(d for d in data["definitions"] if d["object"] == "provider-a.o")
    helper = next(c for c in a_def["calls"] if c["name"] == "sentinel")
    assert not helper["relocations"] and helper["defined_in_object"] is None
    assert all(count["acerto"] == len(gold) for count in stages_count.values()), gold

    coverage = {}
    for case in data["cases"]:
        scope = Counter(dict.fromkeys(("ocorrencias", "com_tabela", "com_elf", "com_definicao"), 0))
        states = Counter()
        for use in case["uses"]:
            observed = stages(data, case, use)
            scope.update(dict(ocorrencias=1, com_tabela="slot" in observed["generated"],
                              com_elf="symbol" in observed["elf"], com_definicao=bool(observed["candidates"])))
            states[use["state"]] += 1
        coverage[case["unit"]] = dict(scope, states=dict(states), statuses={
            mode: result["status"] for mode, result in case["runs"].items()})

    return dict(gold=gold, scores=stages_count, controls=controls, coverage=coverage, inverse=inverses,
                internal=dict(gtdriver=internal, link=real["selected"].get("hb_gtAlert"), helper=helper),
                regressions=dict(skipped=True, target=True, message=True),
                links={key: dict(status=link["status"], selected=list(link["selected"]),
                                 execution=link.get("execution")) for key, link in data["links"].items()})
