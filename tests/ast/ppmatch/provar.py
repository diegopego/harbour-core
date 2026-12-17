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
    ("unclosed", "END MATCH", "ENDCASE", "falta END MATCH em r"),
    ("type", "AS Resultado", "AS Inexistente", "union desconhecida"),
]
for name, old, new, error in cases:
    folder = prepare(name)
    change(folder, "texto.prg", old, new)
    compile_unit(folder, "texto.prg", (error,))
print("OK invalid branches, inactive branch, missing closure and unknown union")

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
