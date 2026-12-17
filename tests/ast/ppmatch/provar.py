"""Check the unchanged consumers before and after extending the shared union."""
import argparse
from pathlib import Path
import shutil
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("bin", type=Path)
parser.add_argument("out", type=Path)
args = parser.parse_args()
tools, root = args.bin.resolve(), args.out.resolve()
root.mkdir()
here = Path(__file__).resolve().parent
modules = ["main.prg", "texto.prg", "duplo.prg"]


def prepare(name):
    folder = root / name
    folder.mkdir()
    for pattern in ("*.ch", "*.prg"):
        for path in here.glob(pattern):
            shutil.copyfile(path, folder / path.name)
    shutil.copyfile(here.parent / "ppblocks/blocos.ch", folder / "blocos.ch")
    return folder


def run(folder, command, log, errors=()):
    proc = subprocess.run(command, cwd=folder, timeout=40, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (folder / log).write_bytes(proc.stdout)
    if bool(proc.returncode) != bool(errors) or any(x.encode() not in proc.stdout for x in errors):
        raise RuntimeError((log, proc.returncode, proc.stdout[:600]))
    return proc.stdout


def compile_unit(folder, name, errors=()):
    run(folder, [tools / "hbpp", name, "-q2", "-w"], name + ".pp.log", errors)
    run(folder, [tools / "harbour", name, "-n", "-gh", "-p", "-p+", "-w3", "-es2", "-q0"],
        name + ".compiler.log", ("E0019", *errors) if errors else ())


def execute(folder, sources, output):
    for mode in ("-gc0", "-gc3"):
        run(folder, [tools / "hbmk2", *sources, mode, "-gtstd", "-quiet", "-q0", "-w3", "-es2"],
            sources[0] + mode + ".log")
        actual = run(folder, [folder / Path(sources[0]).stem], sources[0] + mode + ".txt")
        if actual.split() != output.encode().split():
            raise RuntimeError(actual)


base = prepare("base")
for name in modules:
    compile_unit(base, name)
execute(base, modules, "ok erro ambos interno externo")
execute(base, ["sonda.prg"], """BEGIN SEQUENCE NAMED Pedido -> CORPO, Pedido, VAZIA
BEGIN SEQUENCE NAMED Item -> CORPO, Item, CORPO, Pedido, VAZIA
RECOVER -> TRATAMENTO, Item, CORPO, Pedido, VAZIA
END SEQUENCE NAMED Item -> CORPO, Pedido, VAZIA
END SEQUENCE NAMED Pedido -> VAZIA""")
print("OK two variants, three matches and live PP queries")


def change(folder, name, old, new):
    path = folder / name
    data = path.read_text()
    if data.count(old) != 1:
        raise RuntimeError((name, old))
    path.write_text(data.replace(old, new))


for name in ("missing", "fixed"):
    folder = prepare(name)
    change(folder, "resultado.ch", "Falha( erro )", "Falha( erro ), Pendente( prazo )")
    if name == "missing":
        for module in modules:
            if (folder / module).read_bytes() != (base / module).read_bytes():
                raise RuntimeError(module)
        compile_unit(folder, "main.prg")
        compile_unit(folder, "texto.prg", ("falta Pendente em r",))
        compile_unit(folder, "duplo.prg", ("falta Pendente em b", "falta Pendente em a"))
        print("OK only resultado.ch changed, all three missing branches diagnosed")
    else:
        change(folder, "texto.prg", "   END MATCH", '   RAMO Pendente\n      saida := r[ "prazo" ]\n   END MATCH')
        change(folder, "duplo.prg", "      END MATCH",
               '      RAMO Pendente\n         s := "dentro"\n      END MATCH')
        change(folder, "duplo.prg", "\n   END MATCH", '\n   RAMO Pendente\n      s := "fora"\n   END MATCH')
        change(folder, "main.prg", "   OutStd( Texto", '   LOCAL c := NOVO Resultado Pendente( "amanha" )\n   OutStd( Texto')
        change(folder, "main.prg", "   RETURN", '   OutStd( Texto( c ), Duplo( a, c ), Duplo( c, a ) )\n   RETURN')
        for module in modules:
            compile_unit(folder, module)
        execute(folder, modules, "ok erro ambos interno externo amanha dentro fora")
        print("OK extended union and restored coverage")

cases = [
    ("duplicate", "RAMO Falha", "RAMO Sucesso", "ramo desconhecido ou repetido Sucesso"),
    ("unknown", "RAMO Falha", "RAMO Outra", "ramo desconhecido ou repetido Outra"),
    ("inactive", "   RAMO Falha", "#ifdef INATIVO\n   RAMO Falha\n#endif", "falta Falha em r"),
    ("unclosed", "END MATCH", "ENDCASE\n   VERIFICAR MATCHES", "falta END MATCH em r"),
    ("type", "AS Resultado", "AS Inexistente", "union desconhecida"),
]
for name, old, new, error in cases:
    folder = prepare(name)
    change(folder, "texto.prg", old, new)
    compile_unit(folder, "texto.prg", (error,))
print("OK invalid branches, inactive branch, missing closure and unknown union")

# END MATCH checks exhaustiveness itself. Without any closing token the parser
# sees the unclosed DO CASE. Native closers bypass the PP's PM_CLOSE rule.
missing = prepare("missing_end")
change(missing, "texto.prg", "   END MATCH", "")
run(missing, [tools / "harbour", "texto.prg", "-n", "-gh", "-q0"],
    "missing.log", ("E0017", "CASE"))
for closer in ("END", "ENDCASE"):
    folder = prepare("bypass_" + closer)
    change(folder, "texto.prg", '   RAMO Falha\n      saida := r[ "erro" ]\n   END MATCH', "   " + closer)
    compile_unit(folder, "texto.prg")
    change(folder, "texto.prg", "   RETURN saida", "   VERIFICAR MATCHES\n   RETURN saida")
    compile_unit(folder, "texto.prg", ("falta END MATCH em r",))
print("OK missing closer and optional PP diagnostic for native closers")

# The compiler needs no -p, -p+ or program execution. The PP itself reports the current list.
states = """VAZIA
CORPO, Pedido, VAZIA
CORPO, Item, CORPO, Pedido, VAZIA
TRATAMENTO, Item, CORPO, Pedido, VAZIA
CORPO, Pedido, VAZIA
VAZIA""".splitlines()
for program, args in (("hbpp", ["-w"]), ("harbour", ["-n", "-gh", "-q0", "-w3", "-es2"])):
    output = run(base, [tools / program, "consulta.prg", *args], program + "-consulta.txt")
    if output.decode().splitlines()[-6:] != states:
        raise RuntimeError(output)
print("OK direct #stdout inspection during preprocessing")


def records(name):
    folder = prepare(name)
    for path in (here / "records").glob("*"):
        if path.suffix in (".prg", ".ch"):
            shutil.copyfile(path, folder / path.name)
    return folder


sample = records("records")
for module in ("main.prg", "leitura.prg"):
    compile_unit(sample, module)
execute(sample, ["main.prg", "leitura.prg"], "Bia 8 Ana 21 4 12 0 6.00 12 estoque .T.")
print("OK records, nested constructors, variants with 0-3 fields and qualified tags")

changed = records("records_missing")
change(changed, "tipos.ch", "Vazio,", "Vazio, Quadrado( lado ),")
compile_unit(changed, "leitura.prg", ("falta Quadrado em x",))
for label, declaration, diagnostic in [
        ("duplicate_field", "RECORD R( id, Id )", "campo repetido"),
        ("reserved", "UNION U = A( id, tipo ), B", "campo reservado"),
        ("variant_field", "UNION U = A( id, id ), B", "campo repetido"),
        ("duplicate_case", "UNION U = A, B, A( id )", "variante repetida"),
        ("duplicate_type", "UNION U = A, B\nRECORD U( id )", "tipo duplicado")]:
    folder = records(label)
    (folder / "test.prg").write_text('#include "registro.ch"\n' + declaration + '\nPROCEDURE Main()\nRETURN\n')
    compile_unit(folder, "test.prg", (diagnostic,))
print("OK coverage and invalid declarations")

for i, expression in enumerate(("NOVO Cliente( 1, 2 )", "NOVO Forma Retangulo( 1, 2, 3 )",
                                "NOVO Forma Vazio( 1 )")):
    folder = records("arity" + str(i))
    (folder / "test.prg").write_text('#include "tipos.ch"\nFUNCTION Teste()\n   RETURN ' + expression + '\n')
    # A constructor that fails to match remains in the source. The parser rejects it.
    run(folder, [tools / "harbour", "test.prg", "-n", "-gh", "-p", "-q0"], "arity.log", ("E0030",))
print("OK parser rejected unmatched constructors")

wide = records("wide")
names = ", ".join(f"f{i}" for i in range(1, 33))
values = ", ".join(map(str, range(1, 33)))
(wide / "wide.prg").write_text(f'''#include "registro.ch"
RECORD Lote( {names} )
UNION Evento = Inicio, Dados( {names} ), Fim
PROCEDURE Main()
   LOCAL a := NOVO Lote( {values} )
   LOCAL b := NOVO Evento Dados( {values} )
   OutStd( Len( a ), Len( b ), a[ "f32" ], b[ "f17" ], b[ "tipo" ] )
   RETURN
''')
compile_unit(wide, "wide.prg")
execute(wide, ["wide.prg"], "33 33 32 17 Evento.Dados")
print("OK 32 fields in both a record and a variant")

# Pattern names should behave like temporary projections, not function locals.
compile_unit(sample, "escopos.prg")
execute(sample, ["escopos.prg"], "111 112")
ppo = (sample / "escopos.ppo").read_text()
for expected in ('n := x[ "raio" ]', 'n += y[ "raio" ]', 'n += x[ "raio" ]',
                 'n := x[ "largura" ] * x[ "altura" ]', 'RETURN n + valor'):
    if expected not in ppo:
        raise RuntimeError((expected, ppo))
for label, new, error in [
        ("few", "Retangulo( base )", "assinatura incorreta"),
        ("many", "Retangulo( p, q, r )", "assinatura incorreta"),
        ("repeated", "Retangulo( base, BASE )", "nome repetido"),
        ("receiver", "Retangulo( x, altura )", "nome de receptor ativo")]:
    folder = records("pattern_" + label)
    change(folder, "leitura.prg", "Retangulo( largura, altura )", new)
    compile_unit(folder, "leitura.prg", (error,))
print("OK aliases, nesting, restoration and invalid patterns")

# Check the temporary rule table with hbpp alone, after the final arm.
probe = (sample / "escopos.prg").read_text() + "\nPM_DEFER Forma x\nvalor h PM_TYPE( x )\n"
(sample / "cleanup.prg").write_text(probe)
run(sample, [tools / "hbpp", "cleanup.prg", "-q2", "-w"], "cleanup.log")
if not (sample / "cleanup.ppo").read_text().strip().endswith("PM_DEFER Forma x\nvalor h PM_TYPE( x )"):
    raise RuntimeError("temporary substitution survived END MATCH")

# A writable alias is observable: this is a limitation, not a new LOCAL.
(sample / "write.prg").write_text('''#include "registro.ch"
UNION Caixa = Cheia( dado ), Vazia
PROCEDURE Main()
   LOCAL item := NOVO Caixa Cheia( 2 )
   MATCH item AS Caixa
   RAMO Cheia( valor )
      valor := 9
   RAMO Vazia
   END MATCH
   OutStd( item[ "dado" ] )
   RETURN
''')
compile_unit(sample, "write.prg")
execute(sample, ["write.prg"], "9")
print("OK cleanup and write-through control")

(wide / "pattern.prg").write_text(f'''#include "registro.ch"
UNION Evento = Inicio, Dados( {names} ), Fim
PROCEDURE Main()
   LOCAL e := NOVO Evento Dados( {values} )
   MATCH e AS Evento
   RAMO Inicio
   RAMO Dados( {names} )
      OutStd( f1, f17, f32 )
   RAMO Fim
   END MATCH
   RETURN
''')
compile_unit(wide, "pattern.prg")
execute(wide, ["pattern.prg"], "1 17 32")

depth = 100
data = '#include "resultado.ch"\nPROCEDURE Main()\nLOCAL v := 0\n'
for i in range(1, depth + 1):
    data += f'LOCAL r{i} := NOVO Resultado Sucesso( {i} )\n'
for i in range(1, depth + 1):
    data += f'MATCH r{i} AS Resultado\nRAMO Sucesso( v )\nOutStd( v )\n'
for i in range(depth, 0, -1):
    data += 'OutStd( v )\nRAMO Falha\nEND MATCH\n'
data += 'OutStd( v )\nRETURN\n'
(base / "shadow.prg").write_text(data)
compile_unit(base, "shadow.prg")
sequence = [*range(1, depth + 1), *range(depth, -1, -1)]
execute(base, ["shadow.prg"], " ".join(map(str, sequence)))
print("OK 32 projections and 100 levels with the same alias")

# Compare only after suppressing line numbers and keeping the module name fixed.
compile_unit(sample, "explicito.prg")
execute(sample, ["explicito.prg"], "100 12 100")
for mode, target in (("bare", 'objeto:item[ "dado" ]'), ("explicit", "objeto:valor")):
    probe = (sample / "write.prg").read_text().replace("valor := 9", "OutStd( objeto:valor )")
    if mode == "explicit":
        probe = "#define PM_EXPLICIT_FIELDS\n" + probe
    (sample / (mode + ".prg")).write_text(probe)
    run(sample, [tools / "hbpp", mode + ".prg", "-q2", "-w"], mode + ".log")
    if target not in (sample / (mode + ".ppo")).read_text():
        raise RuntimeError(mode)

for name in ("leitura", "manual"):
    shutil.copyfile(sample / (name + ".prg"), sample / "compare.prg")
    run(sample, [tools / "harbour", "compare.prg", "-n", "-gh", "-l", "-w3", "-es2", "-q0"],
        name + ".compare.log")
    (sample / "compare.hrb").replace(sample / (name + "-no-lines.hrb"))
if (sample / "leitura-no-lines.hrb").read_bytes() != (sample / "manual-no-lines.hrb").read_bytes():
    raise RuntimeError("different HRBs")
print("OK explicit mode, selector collision control and identical HRBs without line numbers")
