"""Run on Linux with python3 testar.py /path/to/hbmk2 NEW_DIR [--original]."""
import sys
import shutil
import subprocess
import time
from pathlib import Path

hbmk = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir()
here = Path(__file__).resolve().parent
for header in ("registro.ch", "match.ch"):
    shutil.copy(here.parent / header, out)


def replace(path, old, new):
    data = path.read_text()
    assert data.count(old) == 1
    time.sleep(1.1)
    path.write_text(data.replace(old, new))


for mode in ("full", "native"):
    folder = out / mode
    shutil.copytree(here / "src", folder / "src")
    shutil.copytree(here / "include", folder / "include")
    shutil.copy(here / "loja.hbp", folder)

    def build(label, errors=(), stale=False):
        result = subprocess.run([hbmk, "loja.hbp", "-head=" + mode, "-q0"],
                                cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                timeout=30)
        (folder / (label + ".log")).write_bytes(result.stdout)
        print(mode, label, result.returncode)
        if bool(result.returncode) != (bool(errors) and not stale) or any(
                e.encode() not in result.stdout for e in errors):
            raise RuntimeError(result.stdout)
        if not result.returncode:
            actual = subprocess.check_output([folder / "loja"], cwd=folder, timeout=5)
            if actual.split() != b"Pedido 42 120 invalido 0".split():
                raise RuntimeError(actual)

    build("base")
    build("unchanged")
    replace(folder / "include/dominio.ch", "Recusado( motivo )",
            "Recusado( motivo ), Pendente")
    stale = mode == "native" and "--original" in sys.argv
    build("changed", ["falta Pendente em estado"], stale)
    replace(folder / "src/texto.prg", "   END MATCH",
            '   RAMO Pendente\n      texto := "aguardando"\n   END MATCH')
    build("partial", ["falta Pendente em item"], stale)
    replace(folder / "src/total.prg", "   END MATCH",
            "   RAMO Pendente\n      valor := 0\n   END MATCH")
    build("fixed")
    replace(folder / "src/fabrica.prg", "IF total < 0",
            "IF total == -1\n      RETURN NOVO Situacao Pendente()\n   ELSEIF total < 0")
    result = subprocess.run([hbmk, "loja.hbp", "-head=" + mode, "-q0"], cwd=folder,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
    (folder / "new.log").write_bytes(result.stdout)
    result.check_returncode()
    assert subprocess.check_output([folder / "loja"], timeout=5).split() == b"Pedido 42 120 aguardando 0".split()
