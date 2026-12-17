"""Run hbpp before harbour and keep all evidence in a fresh directory (Linux)."""
import argparse
from pathlib import Path
import shutil
import subprocess

args = argparse.ArgumentParser()
args.add_argument("bin", type=Path)
args.add_argument("out", type=Path)
options = args.parse_args()
tools, out = options.bin.resolve(), options.out.resolve()
here = Path(__file__).resolve().parent
out.mkdir()
for pattern in ("*.prg", "*.ch"):
    for path in here.glob(pattern):
        shutil.copyfile(path, out / path.name)


def run(command, log, error=None):
    result = subprocess.run(command, cwd=out, timeout=40,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (out / log).write_bytes(result.stdout)
    if bool(result.returncode) != bool(error) or (error and error not in result.stdout):
        raise RuntimeError((log, result.returncode, result.stdout))
    return result.stdout


def preprocess(name, error=None):
    run([tools / "hbpp", name + ".prg", "-w", "-q0"], name + ".pp.log", error)
    if not error:
        ppo = out / (name + ".ppo")
        data = ppo.read_bytes()
        if any(token in data for token in (b"PP_", b"<@>", b"NAMED", b"ESTADO", b"COTAR")):
            raise RuntimeError((name, data))
        ppo.rename(out / (name + ".hbpp.ppo"))
        return data


def exercise(name, expected, *others):
    source = name + ".prg"
    data = preprocess(name)
    run([tools / "harbour", source, "-n", "-q0", "-gh", "-l", "-p", "-p+", "-w3", "-es2"],
        name + ".compiler.log")
    for mode in ("-gc0", "-gc3"):
        run([tools / "hbmk2", source, *others, "-q0", "-quiet", "-gtstd", "-w3", "-es2", mode],
            name + mode + ".log")
        actual = run([out / name], name + mode + ".txt")
        if actual.split() != expected.split():
            raise RuntimeError((name, mode, actual))
    print("OK", name)
    return data


expected = b"Pedido CORPO Item CORPO Item TRATAMENTO invalido Item FINAL Pedido CORPO Pedido FINAL"
exercise("main", expected)
exercise("nativo", expected)
if (out / "main.hrb").read_bytes() != (out / "nativo.hrb").read_bytes():
    raise RuntimeError("different HRBs with -l")
exercise("escopo", b"ANONIMO CORPO Externo TRATAMENTO")
prices = exercise("cotacao", b"100 80 100", "tarifas.prg")
if prices.count(b"Varejo(") != 2 or prices.count(b"Atacado(") != 1:
    raise RuntimeError(prices)

# These diagnostics must come from hbpp, without ever invoking the parser.
cases = {
    "invertido": ("BEGIN SEQUENCE NAMED A\nBEGIN SEQUENCE NAMED B\nEND SEQUENCE NAMED A",
                  "esperado B recebido A"),
    "fechado": ("BEGIN SEQUENCE NAMED A\nEND SEQUENCE NAMED A\nESTADO", "ESTADO fora"),
    "solto": ("END SEQUENCE", "END SEQUENCE sem BEGIN"),
    "aberto": ("BEGIN SEQUENCE NAMED A\nVERIFICAR BLOCOS", "bloco aberto A"),
    "recuperar": ("RECOVER", "RECOVER sem BEGIN"),
    "duplo": ("BEGIN SEQUENCE\nRECOVER\nRECOVER", "RECOVER invalido"),
    "tarde": ("BEGIN SEQUENCE\nALWAYS\nRECOVER", "na fase FINAL"),
    "final": ("BEGIN SEQUENCE\nALWAYS\nALWAYS", "ALWAYS duplicado"),
    "sem_preco": ("COTAR 1", "COTAR fora"),
    "sem_inicio": ("FIM PRECO", "FIM PRECO sem abertura"),
    "sem_fim": ("COM PRECO Varejo\nVERIFICAR PRECOS", "falta FIM PRECO para Varejo"),
}
for name, (body, message) in cases.items():
    (out / (name + ".prg")).write_text('#include "blocos.ch"\n#include "precos.ch"\n' + body + '\n')
    preprocess(name, message.encode())
print("OK", len(cases), "diagnostics from hbpp alone")

# A negative control. A bare END is not in our vocabulary and leaves stale state.
(out / "limite.prg").write_text('#include "blocos.ch"\nBEGIN SEQUENCE NAMED A\nEND\nESTADO\n')
if b'OutStd( "A", "CORPO"' not in preprocess("limite"):
    raise RuntimeError("unexpected handling of bare END")
print("Confirmed limitation: bare END does not pop the PP stack")
