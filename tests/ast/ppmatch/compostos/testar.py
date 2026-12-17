"""Run with python3 testar.py /path/to/harbour/bin NEW_DIR on Linux."""
from pathlib import Path
import shutil
import subprocess
import sys

here = Path(__file__).resolve().parent
tools, out = map(lambda s: Path(s).resolve(), sys.argv[1:])
out.mkdir()


def prepare(label):
    folder = out / label
    folder.mkdir()
    for src in [here / f for f in ("dominio.ch", "main.prg", "descrever.prg")] + [
            here.parent / f for f in ("match.ch", "registro.ch", "composto.ch")]:
        shutil.copy(src, folder)
    return folder


def change(folder, file, before, after):
    path = folder / file
    data = path.read_text()
    if data.count(before) != 1:
        raise ValueError(before)
    path.write_text(data.replace(before, after))


def run(folder, label, cmd, error=None):
    result = subprocess.run(cmd, cwd=folder, timeout=20, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (folder / (label + ".log")).write_bytes(result.stdout)
    if bool(result.returncode) != bool(error) or (error and error.encode() not in result.stdout):
        raise RuntimeError((folder.name, result.returncode, result.stdout))
    return result.stdout.split()


def check(folder, module="descrever.prg", error=None):
    run(folder, module, [tools / "harbour", module, "-n", "-gh", "-p", "-p+", "-w3", "-es2", "-q0"], error)


def execute(folder, expected):
    for mode in ("-gc0", "-gc3"):
        run(folder, mode, [tools / "hbmk2", "main.prg", "descrever.prg", mode, "-gtstd", "-w3", "-es2", "-q0"])
        actual = run(folder, mode + "-run", [folder / "main"])
        if actual != expected.split():
            raise RuntimeError(actual)


base = prepare("base")
check(base)
execute(base, b"Ana 21 suspenso erro")
print("OK nested union and record")
for label, before, after, error in [
    ("inner", ", Suspenso", ", Suspenso, Pendente", "falta Pendente em situacaoAtual"),
    ("outer", ", Falha( motivo )", ", Falha( motivo ), Cancelado", "falta Cancelado em res"),
    ("rename", "nome, idade", "nome, anos", "campos invalidos Cliente"),
    ("add", "nome, idade", "nome, idade, email", "campos invalidos Cliente"),
    ("drop", "nome, idade", "nome", "campos invalidos Cliente"),
    ("order", "nome, idade", "idade, nome", "campos invalidos Cliente"),
    ("wrong_key", "Ativo( pessoa ),", "Ativo( outro ),", "assinatura invalida"),
    ("arity", "Ativo( pessoa ),", "Ativo( pessoa, id ),", "assinatura invalida"),
    ("unknown", "AS Cliente", "AS Desconhecido", "tipo interno desconhecido"),
    ("duplicate", "AS Cliente", "AS Cliente\nCONTEM Situacao Ativo( pessoa ) AS Cliente", "contrato duplicado"),
    ("missing", "CONTEM Situacao Ativo( pessoa ) AS Cliente", "", "contrato ausente"),
    ("wrong_type", "AS Cliente", "AS Resultado", "contrato ausente"),
]:
    folder = prepare(label)
    change(folder, "dominio.ch", before, after)
    check(folder, error=error)
    print("OK", label, error)

fixed = prepare("fixed")
change(fixed, "dominio.ch", ", Suspenso", ", Suspenso, Pendente")
change(fixed, "descrever.prg", "      RAMO Suspenso", '      RAMO Pendente\n         texto := "novo"\n      RAMO Suspenso')
change(fixed, "main.prg", "NOVO Situacao Suspenso()", "NOVO Situacao Pendente()")
execute(fixed, b"Ana 21 novo erro")
print("OK new variant executed")

# Document the limits. Compile these counterexamples without running them.
wrong = prepare("wrong_value")
change(wrong, "main.prg", "Ativo( clienteAtual )", "Ativo( clienteAtual[ \"idade\" ] )")
check(wrong, "main.prg")
check(out / "order", "main.prg")
print("LIMIT incorrect payload and reordered positional constructor still compile")

for label, names, values, expected in [
    ("original", "nome, idade", '"Ana", 21', b"Ana 21"),
    ("stale", "idade, nome", '"Ana", 21', b"21 Ana"),
    ("updated", "idade, nome", '21, "Ana"', b"Ana 21"),
]:
    folder = prepare("positional_" + label)
    change(folder, "dominio.ch", "nome, idade", names)
    (folder / "sonda.prg").write_text(
        '#include "dominio.ch"\nPROCEDURE Main()\n'
        f'   LOCAL x := NOVO Cliente( {values} )\n'
        '   OutStd( x[ "nome" ], x[ "idade" ], hb_eol() )\n   RETURN\n')
    run(folder, "build", [tools / "hbmk2", "sonda.prg", "-gtstd", "-w3", "-es2", "-q0", "-p"])
    result = run(folder, "values", [folder / "sonda"])
    if result != expected.split():
        raise RuntimeError(result)
    print(label, b" ".join(result).decode())

for fields, values, expression in [
    ("nome", '"Ana"', 'CAMPO( nome ) + " 21"'),
    ("nome, idade, uf", '"Ana", 21, "SP"', 'CAMPO( nome ) + " " + hb_ntos( CAMPO( idade ) ) + CAMPO( uf )'),
]:
    folder = prepare("width" + str(len(fields.split(","))))
    for file in ("dominio.ch", "descrever.prg"):
        change(folder, file, "nome, idade", fields)
    change(folder, "main.prg", '"Ana", 21', values)
    change(folder, "descrever.prg", 'CAMPO( nome ) + " " + hb_ntos( CAMPO( idade ) )', expression)
    execute(folder, b"Ana 21SP suspenso erro" if "uf" in fields else b"Ana 21 suspenso erro")
print("OK one and three fields")
