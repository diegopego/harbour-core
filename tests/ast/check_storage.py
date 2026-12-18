"""Cross-read actual Harbour serialized data before and after a PP rename."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
import tempfile

from hbref import preview
from nominal_contracts import build, ROOT
from reopen import update

PP = Path(__file__).resolve().parent / "ppmatch"
BIN = ROOT / "bin/linux/gcc"
MODULES = ["main.prg", "fabrica.prg", "descrever.prg"]
OPS = [("record", "dominio.ch", "Cliente", "Pessoa"),
       ("field", "Cliente", "nome", "apelido"),
       ("union", "dominio.ch", "Situacao", "Estado"),
       ("variant", "Situacao", "Ativo", "Vigente"),
       ("field", "Situacao.Ativo", "pessoa", "titular"),
       ("variant", "Situacao", "Suspenso", "Inativo"),
       ("field", "Resultado.Falha", "motivo", "detalhe"),
       ("field", "Resultado.Sucesso", "dados", "conteudo")]


def compile_app(folder, mode):
    exe = work / (folder.name + mode)
    subprocess.run([BIN / "hbmk2", *MODULES, "-i" + str(PP), "-gtstd", "-q0", "-quiet",
                    "-w3", "-es2", mode, "-o" + str(exe)], cwd=folder, check=True, timeout=40)
    return exe


def run(exe, source="-"):
    output = work / (exe.name + ("-made" if source == "-" else "-read"))
    result = subprocess.check_output([exe, source, output], timeout=10)
    assert result.split() == b"Ana 21 suspenso erro".split(), result
    return output


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    root = work / "pinned"
    shutil.copytree(PP / "storage", root)
    shutil.copy(PP / "compostos/descrever.prg", root)
    plain = work / "plain"
    shutil.copytree(root, plain)
    shutil.copy(PP / "compostos/dominio.ch", plain)
    if "--legacy" in sys.argv:
        for name in ("match.ch", "registro.ch", "composto.ch", "compostos/dominio.ch"):
            previous = subprocess.check_output(["git", "show", "04c03d0:tests/ast/ppmatch/" + name], cwd=ROOT)
            (plain / Path(name).name).write_bytes(previous)
    db = work / "project.sqlite"
    update(db, work, root, MODULES, [PP])
    report, changes = preview(work, root, MODULES, OPS, [PP], db)
    live, fresh = preview(work, root, MODULES, OPS, [PP])
    assert changes == fresh and report == dict(live, indexed=True)
    assert report["storageVerified"] == list(range(len(OPS))) and not report["review"], report
    assert b"STORAGE Estado Vigente titular AS pessoa" in changes["dominio.ch"]
    after = work / "after"
    shutil.copytree(root, after)
    for name, data in changes.items():
        (after / name).write_bytes(data)
    print("OK", report["sites"], "sites", sorted(changes))
    for mode in ("-gc0", "-gc3"):
        original, pinned, renamed = [compile_app(d, mode) for d in (plain, root, after)]
        old, mapped, new = map(run, (original, pinned, renamed))
        data = old.read_bytes()
        assert all(s in data for s in (b"Situacao.Ativo", b"Cliente", b"nome", b"pessoa"))
        assert data == mapped.read_bytes() == new.read_bytes()
        assert run(renamed, old).read_bytes() == run(original, new).read_bytes() == data
        print(mode, len(data), hashlib.sha256(data).hexdigest())

    subprocess.run([BIN / "hbmk2", "escopos.prg", "-i" + str(PP), "-gtstd", "-q0", "-quiet",
                    "-w3", "-es2", "-o" + str(work / "scopes")], cwd=root, check=True, timeout=40)
    scopes = subprocess.check_output([work / "scopes"], timeout=10)
    assert scopes.split() == b"OldA.FirstOld 1 2 3 B.First 5 Un 7".split(), scopes
    header = root / "dominio.ch"
    base = header.read_text()
    for invalid, error in [("idade AS nome", b"duplicate storage member"),
                           ("idade AS tipo", b"reserved storage key"),
                           ("idade AS idade\nSTORAGE Cliente idade AS anos", b"duplicate storage mapping")]:
        header.write_text(base.replace("idade AS idade", invalid))
        proc = subprocess.run([BIN / "harbour", "fabrica.prg", "-i" + str(PP), "-n", "-gh", "-q0"],
                              cwd=root, capture_output=True, timeout=10)
        assert proc.returncode and error in proc.stdout + proc.stderr, (invalid, proc.stderr)
    for bad, message in [(base.replace("idade AS idade", "ausente AS idade"), "unknown STORAGE path"),
                         (base.replace("STORAGE Cliente idade AS idade", "").replace("nome AS nome",
                                                                                     "nome AS idade"),
                          "storage collision")]:
        header.write_text(bad)
        try:
            preview(work, root, MODULES, OPS, [PP])
        except ValueError as exc:
            assert message in str(exc), exc
        else:
            raise AssertionError(message)
    print("OK invalid identifiers and collisions")
