"""Preview PP data symbols in isolated PRG/CH projects and run the candidates."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from hbref import preview
from nominal_contracts import ROOT, build
from reopen import update

HERE = Path(__file__).resolve().parent / "ppmatch"
BIN = ROOT / "bin/linux/gcc"


def execute(folder):
    outputs = []
    for mode in ("-gc0", "-gc3"):
        exe = work / "demo"
        subprocess.run([BIN / "hbmk2", *modules, *["-i" + str(p) for p in includes], mode,
                        "-q0", "-quiet", "-gtstd", "-w3", "-es2", "-o" + str(exe)],
                       cwd=folder, check=True, timeout=40)
        outputs.append(subprocess.check_output([exe], cwd=folder, timeout=5).split())
    assert outputs[0] == outputs[1]
    return outputs[0]


def change(path, old, new):
    raw = path.read_text()
    assert raw.count(old) == 1
    path.write_text(raw.replace(old, new))


def exercise(ops, count):
    db = work / (root.name + ".sqlite")
    update(db, work, root, modules, includes)
    report, edits = preview(work, root, modules, ops, includes, db)
    live, candidate = preview(work, root, modules, ops, includes)
    assert edits == candidate and report == dict(live, indexed=True)
    assert report["sites"] == count, report
    baseline = execute(root)
    for path, data in edits.items():
        (root / path).write_bytes(data)
    assert execute(root) == baseline
    print(root.name, count, sorted(edits), baseline)
    return report


with tempfile.TemporaryDirectory() as temp:
    work = Path(temp).resolve()
    build(work)
    root = work / "nested"
    shutil.copytree(HERE / "compostos", root)
    modules = ["main.prg", "descrever.prg"]
    includes = [HERE]
    report = exercise([("variant", "Situacao", "Ativo", "Vigente"),
                       ("record", "dominio.ch", "Cliente", "Pessoa"),
                       ("field", "Cliente", "nome", "apelido"),
                       ("union", "dominio.ch", "Situacao", "Estado"),
                       ("field", "Situacao.Ativo", "pessoa", "titular")], 19)
    assert b"CAMPO( apelido )" in (root / "descrever.prg").read_bytes()
    assert b"CONTEM Estado Vigente( titular ) AS Pessoa" in (root / "dominio.ch").read_bytes()

    root = work / "same"
    shutil.copytree(HERE / "records", root)
    modules = ["main.prg", "leitura.prg"]
    exercise([("variant", "Entrega", "Cancelada", "Devolvida")], 3)
    change(root / "main.prg", "   RETURN", '   OutStd( e[ "tipo" ], f[ "tipo" ], hb_eol() )\n   RETURN')
    assert execute(root)[-2:] == [b"Entrega.Devolvida", b"Reserva.Cancelada"]
    assert b"NOVO Reserva Cancelada(" in (root / "main.prg").read_bytes()
    assert b"RAMO Devolvida" in (root / "leitura.prg").read_bytes()
    report, edits = preview(work, root, modules, [("field", "Cliente", "nome", "apelido")], includes)
    assert set(edits) == {"tipos.ch"} and sum(n["reason"] == "untyped-subscript" for n in report["review"]) == 2, report
    try:
        preview(work, root, modules, [("variant", "Entrega", "Devolvida", "Retirada")], includes)
    except ValueError as exc:
        assert "occupied" in str(exc)
    else:
        raise AssertionError("occupied variant accepted")

    root = work / "loja"
    shutil.copytree(HERE / "projeto", root)
    modules = ["src/main.prg", "src/fabrica.prg", "src/texto.prg", "src/total.prg"]
    includes = [HERE, root / "include"]
    domain = root / "include/dominio.ch"
    # Supply the profile from loja.hbp in the header for the default-profile probe.
    change(domain, '#include "registro.ch"', '#define PM_EXPLICIT_FIELDS\n#include "registro.ch"')
    exercise([("variant", "Situacao", "Aprovado", "Aceito")], 4)
    change(domain, "Recusado( motivo )", "Recusado( motivo ), Pendente")
    for name, receiver, stmt in [("texto", "estado", 'texto := "aguardando"'), ("total", "item", "valor := 0")]:
        module = "src/" + name + ".prg"
        p = subprocess.run([BIN / "harbour", module, "-n", "-gh", "-q0", "-i" + str(HERE),
                            "-iinclude", "-o" + str(work / "test.hrb")], cwd=root,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10)
        assert p.returncode and ("falta Pendente em " + receiver).encode() in p.stdout, p.stdout
        print("OK missing Pendente", module)
        change(root / module, "   END MATCH", "   RAMO Pendente\n      " + stmt + "\n   END MATCH")
    change(root / "src/fabrica.prg", "IF total < 0",
           "IF total == -1\n      RETURN NOVO Situacao Pendente()\n   ELSEIF total < 0")
    assert execute(root) == b"Pedido 42 120 aguardando 0".split()
    print("OK repaired branches and new runtime path")
