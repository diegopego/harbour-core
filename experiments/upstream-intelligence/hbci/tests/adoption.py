"""Independently specified maintenance questions against the public installed CLI."""
import json
from pathlib import Path
import subprocess
import sys

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]
area, launcher = (Path(arg).resolve() for arg in sys.argv[1:3])
area.mkdir()
app = area / "app"
app.mkdir()
(app / "report.ch").write_text("#xcommand REPORT VALUE => ReportValue()\n")
(app / "main.prg").write_text('#include "report.ch"\n\nPROCEDURE Main()\n   REPORT VALUE\n   RETURN\n')
implementation = app / "report.prg"
implementation.write_text("FUNCTION ReportValue()\n   RETURN 12\n\nFUNCTION NewReportValue()\n   RETURN 13\n")
header = app / "report.ch"
rows = []
failures = []


def invoke(profile, args):
    root = app if profile == "application" else CORE
    return subprocess.run([launcher, "--state-dir", area / "state", "--project", root,
                           "--profile", profile, *args], capture_output=True, timeout=90)


def cli(profile, *args):
    output = invoke(profile, args)
    assert output.returncode == 0, (profile, args, output.stderr.decode())
    return json.loads(output.stdout)


for profile, sources in {
    "core": ("src/rtl/tgetlist.prg",),
    "library": ("contrib/hbnf/aavg.prg", "contrib/hbnf/asum.prg"),
    "utility": ("utils/hbtest/hbtest.prg",),
    "application": ("main.prg", "report.prg"),
}.items():
    opts = [word for source in sources for word in ("--file", source)]
    if profile != "application":
        opts.extend(("-I", "include"))
    cli(profile, "init", *opts)
    indexed = cli(profile, "index", "--details")
    assert indexed["summary"]["accepted"] == len(sources), (profile, indexed)


def question(profile, prompt, expected, args, predicate, *, review=False):
    output = invoke(profile, args)
    data = json.loads(output.stdout) if output.returncode == 0 else {}
    passed = output.returncode == 0 and bool(predicate(data))
    record = dict(profile=profile, question=prompt, expected=expected, command=args, status=output.returncode,
                  reply_bytes=len(output.stdout) + len(output.stderr), queries=1,
                  observed=data.get("observed"), returned=data.get("returned"),
                  source_confirmation=review, result="matched" if passed else "first_attempt_mismatch",
                  rows=data.get("rows", [])[:3])
    if not passed:
        record["reply"] = (output.stdout + output.stderr).decode()[:4000]
        failures.append(prompt)
    rows.append(record)
    return data


def site(data, path, line):
    return any(row.get("site") and row["site"][0].endswith(path) and row["site"][1] == line
               for row in data["rows"])


question("core", "Qual construtor é declarado em tgetlist.prg, sem informar o nome?",
         "HBGETLIST, declaração CREATE CLASS na linha 71",
         ("functions", "--unit", "src/rtl/tgetlist.prg", "--limit", "100"),
         lambda d: any(r["name"] == "HBGETLIST" for r in d["rows"]))
question("core", "Onde o método GetReadVar é registrado?",
         "GetReadVar associado ao catálogo de HBGetList",
         ("classes", "--unit", "src/rtl/tgetlist.prg", "--name", "GetReadVar", "--details"),
         lambda d: d["observed"] == 1 and d["rows"][0]["class_name"] == "HBGetList"
         and d["rows"][0]["implementation_line"] == 755)
question("core", "Qual header fornece GETEXIT para a unidade?",
         "include/getexit.ch na cadeia direta de tgetlist.prg",
         ("includes", "--unit", "src/rtl/tgetlist.prg", "--header", "include/getexit.ch"),
         lambda d: d["observed"] == 1 and len(d["rows"][0]["chain"]) == 2)
question("library", "Onde está a implementação pública de ft_AAvg?",
         "contrib/hbnf/aavg.prg:24",
         ("functions", "--name", "ft_AAvg"), lambda d: d["observed"] == 1 and site(d, "/aavg.prg", 24))
question("library", "ft_AAvg chama a implementação da soma no outro PRG?",
         "Uso na linha 36 com ft_ASum como candidato externo",
         ("uses", "--unit", "contrib/hbnf/aavg.prg", "--name", "ft_ASum"),
         lambda d: site(d, "/aavg.prg", 36) and d["rows"][0]["state"] == "external_candidate", review=True)
question("library", "Quais parâmetros declaram nStartIndex na rotina de média?",
         "Uma declaração na linha 24 de aavg.prg",
         ("symbols", "--unit", "contrib/hbnf/aavg.prg", "--name", "nStartIndex"),
         lambda d: d["observed"] == 1 and site(d, "/aavg.prg", 24))
question("utility", "Onde o conversor privado ListToNArray recebe a lista?",
         "Definição estática em hbtest.prg:664",
         ("functions", "--name", "ListToNArray"),
         lambda d: d["observed"] == 1 and site(d, "/hbtest.prg", 664))
question("utility", "Quais caminhos de opção de exclusão chamam ListToNArray?",
         "Duas chamadas em hbtest.prg:232 e :234",
         ("callers", "--name", "ListToNArray"),
         lambda d: d["observed"] == 2 and all(site(d, "/hbtest.prg", line) for line in (232, 234)))
question("application", "Qual unidade precisa ser revista se report.ch mudar?",
         "Apenas main.prg inclui report.ch",
         ("impact", "--header", "report.ch"),
         lambda d: d["observed"] == 1 and d["rows"][0]["unit"].endswith("/main.prg"))
question("application", "Que chamada vem da regra REPORT VALUE?",
         "REPORT VALUE expande uma chamada de ReportValue",
         ("pp-impact", "--header", "report.ch", "--line", "1"),
         lambda d: any(r.get("name") == "REPORTVALUE" for r in d["rows"]))
header.write_text("#xcommand REPORT VALUE => NewReportValue()\n")
question("application", "A consulta avisa que o índice anterior está desatualizado?",
         "Estado stale e próximo comando update",
         ("uses", "--name", "ReportValue"),
         lambda d: d["state"] == "stale" and "update" in d["next_command"])
assert cli("application", "update")["summary"]["collected"] == 1
question("application", "Depois da edição, qual chamada passou a ser observada?",
         "NewReportValue em uma ocorrência gerada pela regra",
         ("pp-calls", "--name", "NewReportValue"),
         lambda d: d["observed"] == 1 and d["rows"][0]["name"] == "NEWREPORTVALUE")

print(json.dumps(dict(questions=rows, mismatches=failures, query_count=len(rows),
                      reply_bytes=sum(row["reply_bytes"] for row in rows)),
                 ensure_ascii=False, indent=2).replace(str(area), "$AREA").replace(str(CORE), "$CORE"))
if "--require-matches" in sys.argv:
    assert not failures, failures
