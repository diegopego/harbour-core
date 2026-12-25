"""Medir recuperação com subprocessos e gabarito de posições separado."""
import csv
import json
import platform
import re
import statistics
import subprocess
import sys
from pathlib import Path
from time import perf_counter_ns

from hbq import LAB, ROOT
from test_hbq import ALERT, CH, GET, LOCALS, audit_sets, site

CLI = ["python3", "-B", (LAB / "hbq.py").relative_to(ROOT).as_posix()]
RG = ["rg", "--no-config", "--sort", "path", "--color", "never", "--with-filename",
      "--line-number", "--column", "--only-matching"]
REPETITIONS = 7


def execute(command):
    run = subprocess.run(command, cwd=ROOT, capture_output=True, check=False)
    assert run.returncode in (0, 1, 2) and not run.stderr, (command, run.returncode, run.stderr)
    return run.returncode, run.stdout


def coords_text(raw):
    for line in raw.decode().splitlines():
        path, row, col, value = line.split(":", 3)
        yield path, int(row), int(col), value


def scope_from(command):
    _, raw = execute([*command, "--json"])
    scope, = json.loads(raw)["escopos"]
    return scope


def scores(candidates, pertinent, expected, present, facts, proven, *,
           wrong=0, abstain=0, wrong_abstain=0, expected_abstain=0):
    return {"candidatos": candidates, "pertinentes": pertinent, "candidatos_faltantes": expected - present,
            "fatos_solicitados": facts, "fatos_comprovados": proven, "provas_faltantes": facts - proven,
            "vinculos_errados_explicitos": wrong, "abstencoes_corretas": abstain,
            "abstencoes_incorretas": wrong_abstain, "abstencoes_faltantes": expected_abstain - abstain}


def local_scores(raw, answer, point):
    owner, category, _, roles = LOCALS[point]
    expected = {(line, col): role for line, col, role in roles}
    sites_a = [(line, col) for _, line, col, _ in coords_text(raw)]
    pertinent_a = [pos for pos in sites_a if pos in expected]
    facts = 1 + len(expected) + sum(role != "?" for role in expected.values())
    target, = answer["vinculos"]
    uses = target["usos"]
    correct_decl = (site(target["declaracao"]) == point and target["declaracao"]["funcao"] == owner
                    and target["declaracao"]["categoria"] == category)
    hits = [use for use in uses if correct_decl and site(use) in expected]
    proven = int(correct_decl) + len(hits) + sum(
        use["acesso"] == expected[site(use)] and use["acesso"] != "?" for use in hits)
    expected_abstain = sum(role == "?" for role in expected.values())
    a = scores(len(sites_a), len(pertinent_a), len(expected), len(set(pertinent_a)), facts, 0,
               expected_abstain=expected_abstain)
    b = scores(len(uses), len(hits), len(expected), len({site(use) for use in hits}), facts, proven,
               wrong=len(uses) - len(hits) + int(not correct_decl),
               abstain=sum(use["acesso"] == expected[site(use)] == "?" for use in hits),
               wrong_abstain=sum(use["acesso"] == "?" and expected[site(use)] != "?" for use in hits),
               expected_abstain=expected_abstain)
    return a, b


def fragment_scores(raw, answer, profile):
    expected = {(GET, 71, 14), (GET, 78 if profile == "original" else 80, 11), (CH, 128, 74)}
    candidates = list(coords_text(raw))
    # O rg marca a regra inteira. Sua linha contém o separador procurado.
    a_hits = {(path, line, separator_column(col, value) if path == CH else col)
              for path, line, col, value in candidates
              if path != CH or "<ClassName>_<MethodName>" in value} & expected
    record, = answer["registros"]
    parts = [part["fisico"] for part in record["fragmentos"]]
    b_hits = {(s["arquivo"], s["linha"], s["coluna"]) for s in parts} & expected
    a = scores(len(candidates), len(a_hits), 3, len(a_hits), 4, 0)
    b = scores(len(parts), len(b_hits), 3, len(b_hits), 4,
               len(b_hits) + int(record["nome"] == "HBGETLIST_READMODAL"),
               wrong=len(parts) - len(b_hits))
    return a, b


def separator_column(col, value):
    marker = b"<ClassName>"
    return col + value.encode().index(marker + b"_<MethodName>") + len(marker)


def method_lines(profile):
    audit = LAB.parent / "08-composite-origins/results/tgetlist.tsv"
    source = (ROOT / GET).read_bytes()
    with audit.open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["perfil"] != profile or "_ include/hbclass.ch:[5563, 5564]" not in row["fragmentos_fisicos"]:
                continue
            fragment = row["fragmentos_fisicos"].split("; ")[-1]
            match = re.search(r":\[(\d+), \d+\]$", fragment)
            assert match, fragment
            yield source.count(b"\n", 0, int(match[1])) + 1


def inverse_scores(raw, answer, profile):
    expected = audit_sets()[profile]
    lines = set(method_lines(profile))
    candidates = list(coords_text(raw))
    relevant = {(path, line) for path, line, _, _ in candidates if path == GET and line in lines}
    rules = sum(path == CH and line == 128 and separator_column(col, value) == 74
                for path, line, col, value in candidates)
    actual = [row["nome"] for row in answer["registros"]]
    hits = set(actual) & expected
    a = scores(len(candidates), len(relevant) + rules, len(lines), len(relevant), len(expected), 0)
    # A regra é pertinente como apoio e a unidade de prova é uma declaração.
    b = scores(len(actual), len(hits), len(expected), len(hits), len(expected), len(hits),
               wrong=len(actual) - len(hits))
    return a, b


def static_scores(raw, answer):
    candidates = list(coords_text(raw))
    pertinent = {(line, col) for _, line, col, _ in candidates if (line, col) == (37, 7)}
    hit, = answer["ocorrencias"]
    a = scores(len(candidates), len(pertinent), 1, len(pertinent), 1, 0, expected_abstain=1)
    b = scores(1, 1, 1, 1, 1, int(hit["ocorrencia"]["acesso"] == "R"),
               abstain=int(answer["motivo"] == "vinculo_nao_comprovado" and not answer["vinculos"]),
               expected_abstain=1)
    return a, b


def lexical_scores(raw, answer):
    candidates = list(coords_text(raw))
    matched = [item for item in candidates if item[0] == CH and item[1] == 128
               and separator_column(item[2], item[3]) == 74]
    parts = [record["fragmentos"][index] for record in answer["registros"]
             for index in record["fragmentos_no_ponto"]]
    hits = [part for part in parts if part["valor"] == "_" and part["fisico"]["coluna"] == 74]
    a = scores(len(candidates), len(matched), 1, int(bool(matched)), 1, int(bool(matched)))
    b = scores(len(parts), len(hits), 1, int(bool(hits)), 1, int(bool(hits)))
    return a, b


def run_pair(question, a, b, grade, unit, timing):
    a_code, a_raw = execute(a)
    b_code, b_raw = execute(b)
    answer = scope_from(b)
    a_scores, b_scores = grade(a_raw, answer)
    evidence = {"pergunta": question, "unidade_candidatos": unit}
    times = {}
    for label, command, code, raw, metrics in (("A", a, a_code, a_raw, a_scores), ("B", b, b_code, b_raw, b_scores)):
        lines = raw.decode().splitlines()
        evidence[label] = {"argv": command, "exit": code, "bytes_stdout": len(raw), **metrics,
                           "amostra_stdout": lines[:3]}
        times[label] = []
    if timing:
        for iteration in range(REPETITIONS):
            # Alternar a ordem a cada repetição entre os processos aquecidos.
            pairs = [("A", a, a_code, a_raw), ("B", b, b_code, b_raw)]
            for label, command, code, raw in pairs if iteration % 2 == 0 else reversed(pairs):
                start = perf_counter_ns()
                observed = execute(command)
                elapsed = perf_counter_ns() - start
                assert observed == (code, raw), command
                times[label].append(elapsed)
    return evidence, {label: {"amostras_ns": values, "mediana_ns": statistics.median(values)}
                      for label, values in times.items() if values}


def cases():
    for point, start in (((28, 17), (28, 17)), ((87, 10), (87, 10)), ((33, 10), (60, 70))):
        owner, _, name, _ = LOCALS[point]
        yield (f"Em {ALERT} original, liste a declaração e os usos com papéis de {name} "
               f"em {owner}, a partir de {start[0]}:{start[1]}.",
               [*RG, "-iw", name, ALERT],
               [*CLI, "uses", ALERT, "--at", *map(str, start), "--profile", "original"],
               lambda raw, answer, point=point: local_scores(raw, answer, point),
               ["ocorrências textuais", "usos observados"])
    for profile in ("original", "sem-c53"):
        yield (f"Quais fragmentos compõem HBGETLIST_READMODAL em {GET} no perfil {profile}?",
               [*RG, "-i", "-e", r"\b(?:HBGetList_ReadModal|HBGetList|ReadModal)\b",
                "-e", r"#xtranslate __HB_CLS_MTHNAME.*<ClassName>_<MethodName>", GET, CH],
               [*CLI, "fun", GET, "HBGETLIST_READMODAL", "--profile", profile],
               lambda raw, answer, profile=profile: fragment_scores(raw, answer, profile),
               ["ocorrências textuais", "fragmentos ordenados"])
        yield (f"Quais registros usam o sublinhado de {CH}:128:74 em {GET} no perfil {profile}?",
               [*RG, "-i", "-e", r"^\s*METHOD\s+\w+",
                "-e", r"#xtranslate __HB_CLS_MTHNAME.*<ClassName>_<MethodName>", GET, CH],
               [*CLI, "origin", CH, "--at", "128", "74", "--unit", GET, "--profile", profile],
               lambda raw, answer, profile=profile: inverse_scores(raw, answer, profile),
               ["candidatos METHOD e regra", "registros observados"])
    yield (f"Em {ALERT} original, o que se comprova sobre acesso e vínculo de s_lNoAlert em 37:7?",
           [*RG, "-iw", "s_lNoAlert", ALERT],
           [*CLI, "bind", ALERT, "--at", "37", "7", "--profile", "original"],
           static_scores, ["ocorrências textuais", "uso observado"])
    yield (f"Qual é o caractere físico entre <ClassName> e <MethodName> em {CH}:128:74?",
           [*RG, "<ClassName>_<MethodName>", CH],
           [*CLI, "origin", CH, "--at", "128", "74", "--unit", GET, "--profile", "original"],
           lexical_scores, ["correspondências textuais", "registros observados com a mesma contribuição"])


def main(folder):
    observations, timings = [], []
    for question, a, b, grade, unit in cases():
        evidence, times = run_pair(question, a, b, grade, unit, timing=True)
        observations.append(evidence)
        timings.append(times)
    for name, data in (("comparison.json", observations),
                       ("timings.json", {"repeticoes": REPETITIONS, "arquitetura": platform.machine(),
                                         "python": platform.python_version(),
                                         "rg": subprocess.check_output(["rg", "--version"], text=True).splitlines()[0],
                                         "consultas_na_ordem_de_comparison": timings})):
        (folder / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
