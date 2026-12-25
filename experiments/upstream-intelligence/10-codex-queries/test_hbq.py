"""Gabarito e controles. A CLI não importa este módulo."""
from contextlib import redirect_stdout
import csv
import io
import json
import hbq

ALERT = "src/rtl/alert.prg"
GET = "src/rtl/tgetlist.prg"
CH = "include/hbclass.ch"
FIXTURES = hbq.LAB.parent.relative_to(hbq.ROOT) / "09-local-bindings/fixtures"
LOCALS = {
    (28, 17): ("ALERT", "PARAMETER", "cMessage", [(47, 22, "R"), (51, 4, "W"), (51, 25, "R"), (80, 23, "R")]),
    (87, 10): ("HB_ALERT", "LOCAL", "cMessage",
               [(111, 7, "W"), (113, 10, "?"), (116, 7, "W"), (118, 7, "W"), (123, 7, "W"), (153, 23, "R")]),
    (30, 10): ("ALERT", "LOCAL", "cColorHigh", [(55, 7, "W"), (58, 7, "W"), (80, 57, "R")]),
    (88, 10): ("HB_ALERT", "LOCAL", "cColorHigh", [(128, 7, "W"), (131, 7, "W"), (153, 57, "R")]),
    (33, 10): ("ALERT", "LOCAL", "nPos", [(59, 17, "W"), (60, 33, "R"), (60, 70, "R")]),
}


def invoke(*argv, profile="original", read=hbq.checkout_bytes):
    options = ["--profile", profile] if profile else []
    stdout = io.StringIO()
    with redirect_stdout(stdout):
        code = hbq.main([*argv, *options, "--json"], read)
    answer = json.loads(stdout.getvalue())
    assert code == (0 if answer["status"] == "observado" else 2), answer
    return answer


def query_at(command, path, point, *options, **kwargs):
    return invoke(command, path, "--at", *map(str, point), *options, **kwargs)


def scope(answer):
    result, = answer["escopos"]
    return result


def site(row):
    part, = row["fragmentos"]
    physical = part["fisico"]
    return physical["linha"], physical["coluna"]


def offset(path, point):
    rows = hbq.checkout_bytes(path).splitlines(keepends=True)
    line, col = point
    return sum(map(len, rows[:line - 1])) + col - 1


def check_site(row, point, path, name):
    assert site(row) == point, row
    fragment, = row["fragmentos"]
    expected = offset(path, point)
    assert fragment["fisico"] == {"arquivo": path, "bytes": [expected, expected + len(name)],
                                 "linha": point[0], "coluna": point[1]}, fragment
    assert fragment["valor"].casefold() == name.casefold(), fragment


def bind_tests():
    checked = {}
    for point, (owner, category, name, expected) in LOCALS.items():
        start = (60, 70) if name == "nPos" else point
        answer = query_at("uses", ALERT, start)
        profile = scope(answer)
        assert answer["status"] == "observado" and profile["arquivos_registrados"] == "sha256_conferido", answer
        target, = profile["vinculos"]
        row = target["declaracao"]
        check_site(row, point, ALERT, name)
        assert (row["funcao"], row["categoria"]) == (owner, category), row
        actual = [(*site(use), use["acesso"]) for use in target["usos"]]
        assert actual == expected, actual
        for use, (line, col, _) in zip(target["usos"], expected, strict=True):
            check_site(use, (line, col), ALERT, name)
        checked[f"{owner} {name}"] = actual
    for position, access, declaration, name in (
        ((51, 4), "W", (28, 17), "cMessage"), ((51, 25), "R", (28, 17), "cMessage"),
        ((113, 10), "?", (87, 10), "cMessage"), ((113, 27), "?", (90, 10), "cString"),
        ((113, 79), "R", (90, 10), "cString"),
        ((80, 57), "R", (30, 10), "cColorHigh"), ((153, 57), "R", (88, 10), "cColorHigh"),
    ):
        found = scope(query_at("bind", ALERT, position, "--detail"))
        hit, = found["ocorrencias"]
        row = hit["ocorrencia"]
        check_site(row, position, ALERT, name)
        assert row["acesso"] == access
        check_site(found["vinculos"][0]["declaracao"], declaration, ALERT, name)
        assert found["cobertura"]["usos_sem_acesso"] == 2
        if access == "?":
            event, = row["eventos_nativos"]
            assert event["access"] == "reference"
    static = scope(query_at("bind", ALERT, (37, 7)))
    assert static["motivo"] == "vinculo_nao_comprovado" and not static["vinculos"]
    assert static["ocorrencias"][0]["ocorrencia"]["acesso"] == "R"
    assert static["cobertura"]["usos_sem_vinculo"] == 7
    return checked


def audit_sets():
    path = hbq.LAB.parent / "08-composite-origins/results/tgetlist.tsv"
    expected = {}
    with path.open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if "_ include/hbclass.ch:[5563, 5564]" in row["fragmentos_fisicos"]:
                expected.setdefault(row["perfil"], set()).add(row["nome_registrado"])
    assert {key: len(names) for key, names in expected.items()} == {"original": 31, "sem-c53": 23}
    return expected


def functions_tests():
    expected = audit_sets()
    checked = {}
    for profile, site_read, implementation, read_start in (("original", (78, 11), (146, 8), 2754),
                                                          ("sem-c53", (80, 11), (148, 8), 2836)):
        result = scope(invoke("fun", GET, "hbgetlist_readmodal", "--detail", profile=profile))
        record, = result["registros"]
        assert record["nome"] == "HBGETLIST_READMODAL" and record["tipo"] == "FUNCTION"
        assert record["origem"] == "composta_completa" and not record["sintetica"]
        parts = record["fragmentos"]
        assert [part["valor"] for part in parts] == ["HBGetList", "_", "ReadModal"]
        assert [part["bytes_pp"] for part in parts] == [[0, 9], [9, 10], [10, 19]]
        assert [part["fisico"] for part in parts] == [
            {"arquivo": GET, "bytes": [2652, 2661], "linha": 71, "coluna": 14},
            {"arquivo": CH, "bytes": [5563, 5564], "linha": 128, "coluna": 74},
            {"arquivo": GET, "bytes": [read_start, read_start + 9], "linha": site_read[0], "coluna": site_read[1]},
        ]
        from_ch = scope(query_at("origin", CH, (128, 74), profile=profile))
        records = from_ch["registros"]
        assert len(records) == len(expected[profile]) and {r["nome"] for r in records} == expected[profile]
        assert all(r["fragmentos_no_ponto"] == [1] for r in records)
        from_prg = scope(query_at("origin", GET, site_read, profile=profile))
        assert [(r["nome"], r["fragmentos_no_ponto"]) for r in from_prg["registros"]] == [
            ("HBGETLIST_READMODAL", [2])]
        impl = scope(query_at("origin", GET, implementation, profile=profile))
        assert impl["motivo"] == "sem_registro_observado" and not impl["registros"]
        checked[profile] = {"ReadModal": [part["fisico"] for part in parts], "inversa_CH": len(records),
                            "inversa_implementacao": impl["motivo"]}
    both = query_at("origin", CH, (128, 74), profile=None)
    assert {(item["unidade"], item["perfil"], len(item["registros"])) for item in both["escopos"]} == {
        (GET, "original", 31), (GET, "sem-c53", 23)}
    no_vars = scope(query_at("bind", GET, (78, 11)))
    assert no_vars["motivo"] == "perfil_somente_registro_de_funcoes"
    return checked


def changed(path, edit):
    def read(name):
        raw = hbq.checkout_bytes(name)
        return edit(raw) if name == path else raw
    return read


def remove_record(raw):
    data = json.loads(raw)
    case = next(case for case in data["cases"] if case["unit"] == ALERT)
    case["uses"].pop()
    return json.dumps(data).encode()


def missing(_):
    raise FileNotFoundError


def failures():
    data09 = (hbq.LAB.parent.relative_to(hbq.ROOT) / hbq.DATA["09"][0] / "results/observations.json").as_posix()
    assert (hbq.ROOT / "src/rtl/adir.prg").is_file()
    attempts = {
        "fora_dos_dados": (query_at("bind", "src/rtl/adir.prg", (1, 1)), "arquivo_fora_dos_dados"),
        "sem_perfil": (query_at("bind", ALERT, (51, 4), profile="inexistente"), "perfil_ausente"),
        "fora_do_alvo": (scope(query_at("bind", ALERT, (51, 1))), "sem_ocorrencia_observada"),
        "fora_do_intervalo": (scope(query_at("bind", ALERT, (0, 5))), "posicao_invalida"),
        "unidade_invalida": (scope(query_at("bind", "invalid.prg", (1, 1))), "unidade_invalida_ou_sem_paridade"),
        "prg_alterado": (scope(query_at("bind", ALERT, (51, 4), read=changed(ALERT, lambda raw: b"x" + raw[1:]))),
                         "checkout_divergente_ou_indisponivel"),
        "include_alterado": (scope(invoke("fun", GET, "HBGETLIST_READMODAL",
                                         read=changed(CH, lambda raw: b"x" + raw[1:]))),
                             "checkout_divergente_ou_indisponivel"),
        "include_ausente": (scope(invoke("fun", GET, "HBGETLIST_READMODAL", read=changed(CH, missing))),
                            "checkout_divergente_ou_indisponivel"),
        "registro_removido": (query_at("bind", ALERT, (51, 4), read=changed(data09, remove_record)),
                             "integridade_dos_dados"),
    }
    for label, (answer, reason) in attempts.items():
        assert answer["status"] == "insuficiente" and answer["motivo"] == reason, (label, answer)
        assert not answer.get("vinculos") and not answer.get("registros"), answer
    assert attempts["include_alterado"][0]["divergencias"] == [
        {"arquivo": CH, "papel": "dependencia", "motivo": "arquivo_divergente"}]
    assert attempts["prg_alterado"][0]["divergencias"] == [
        {"arquivo": ALERT, "papel": "unidade", "motivo": "arquivo_divergente"}]
    return {label: [answer["status"], reason] for label, (answer, reason) in attempts.items()}


def edge_tests():
    double = (FIXTURES / "double.prg").as_posix()
    repeated = scope(invoke("uses", double, "--bytes", "87", "88", "--detail"))
    a, b = [hit["ocorrencia"] for hit in repeated["ocorrencias"]]
    assert a["fragmentos"][0]["fisico"] == b["fragmentos"][0]["fisico"]
    assert a["nativo"]["sequencia_pp"] != b["nativo"]["sequencia_pp"]
    counts = repeated["vinculos"][0]
    assert (counts["usos_expandidos"], counts["intervalos_fisicos_distintos"],
            counts["eventos_de_resolucao_distintos"]) == (2, 1, 2)
    fused = scope(query_at("uses", "slots.prg", (1, 17), "--detail"))["vinculos"][0]
    assert (fused["usos_expandidos"], fused["intervalos_fisicos_distintos"],
            fused["eventos_de_resolucao_distintos"]) == (3, 3, 2)
    variants = invoke("bind", "slots.prg", "--bytes", "16", "17", "--historical", profile=None)
    assert {result["perfil"]: result["vinculos"][0]["declaracao"]["nome"]
            for result in variants["escopos"]} == {"original": "X", "renomeado": "Y"}
    partial = scope(invoke("uses", "partial.prg", "--bytes", "0", "1", "--detail"))
    assert partial["motivo"] == "sem_ocorrencia_observada"
    part = (FIXTURES / "partial.prg").as_posix()
    raw = hbq.checkout_bytes(part)
    start = raw.index(b"A", raw.index(b"RETURN"))
    result = scope(invoke("bind", part, "--bytes", str(start), str(start + 1)))
    hit, = result["ocorrencias"]
    assert hit["ocorrencia"]["origem"] == "parcial"
    assert hit["ocorrencia"]["fragmentos"][1]["fisico"] is None
    assert hit["ocorrencia"]["acesso"] == "R"
    read = changed(ALERT, lambda raw: b"#" + raw)
    unknown = scope(query_at("bind", ALERT, (51, 4), "--historical", read=read))
    assert unknown["motivo"] == "coordenada_historica_exige_bytes_exatos"
    historical = invoke("bind", ALERT, "--bytes", "1085", "1093", "--historical", read=read)
    assert historical["modo"] == "historico" and historical["status"] == "observado"
    hit, = scope(historical)["ocorrencias"]
    physical = hit["ocorrencia"]["fragmentos"][0]["fisico"]
    assert physical["bytes"] == [1085, 1093] and "coluna" not in physical
    raw = "é\tX\r\nZ".encode()
    assert hbq.span(raw, len(raw), (1, 4), None) == (3, 4)
    assert hbq.span(raw, len(raw), (1, 2), None) == (1, 2)
    assert hbq.coords(raw, 3) == {"linha": 1, "coluna": 4}
    assert hbq.coords(raw, 6) == {"linha": 2, "coluna": 1}
    try:
        hbq.span(raw, len(raw), (1, 5), None)
    except hbq.Insuficiente as error:
        assert error.motivo == "posicao_invalida"
    else:
        raise AssertionError("CR de CRLF selecionado como coluna")
    return {"duas_expansoes": [2, 1, 2], "fusao": [3, 3, 2],
            "origem_parcial_com_vinculo": True, "modo_historico": historical["modo"],
            "perfis_isolados": ["original", "renomeado"],
            "utf8_tab_crlf": True}


def run():
    return {"vinculos": bind_tests(), "funcoes": functions_tests(),
            "controles": failures(), "bordas": edge_tests()}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
