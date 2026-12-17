"""Run with Python 3, a Harbour bin directory and a new evidence directory."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("bin", type=Path)
parser.add_argument("out", type=Path)
args = parser.parse_args()
tools = args.bin.resolve()
out = args.out.resolve()
out.mkdir()
here = Path(__file__).resolve().parent
shutil.copyfile(here / "contar.ch", out / "contar.ch")
expressions = ["1"]
for _ in range(4):
    expressions.append("( " + expressions[-1] + " + 1 )")
expected = {"contador": expressions, "separador": expressions,
            "literal": list("12345"), "destino": ["Um()", "Dois()", "Tres()", "Quatro()", "Cinco()"]}
for name in [*expected, "falha"]:
    source = name + ".prg"
    if name == "falha":
        # Control: remove only the leading command separator.
        data = (here / "separador.prg").read_bytes().replace(b"=> ; GRAVAR", b"=> GRAVAR")
        (out / source).write_bytes(data)
    else:
        shutil.copyfile(here / source, out / source)
    result = subprocess.run([tools / "harbour", source, "-n", "-q0", "-gh", "-p", "-p+", "-w3", "-es2"],
                            cwd=out, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
    (out / (name + ".log")).write_bytes(result.stdout)
    trace = (out / (name + ".ppt")).read_text()
    if name == "falha":
        if (not result.returncode or b"E0020" not in result.stdout or
                "#define CONTADOR ( CONTADOR + 1 )<" not in trace):
            raise RuntimeError((name, result.stdout))
        print(name, "E0020")
        continue
    if result.returncode:
        raise RuntimeError((name, result.stdout))
    ppo = (out / (name + ".ppo")).read_text()
    values = re.findall(r"OutStd\( (.*), hb_eol\(\) \)", ppo)
    if values != expected[name]:
        raise RuntimeError((name, values))
    if name != "destino" and ppo.count('#line 1 "contar.ch"') != 5:
        raise RuntimeError("unexpected include count")
    if name == "separador" and "#define CONTADOR ( 1 + 1 )<" not in trace:
        raise RuntimeError("missing snapshot")
    subprocess.run([tools / "hbmk2", source, "-gtstd", "-q0", "-quiet", "-w3", "-es2"],
                   cwd=out, check=True, timeout=45)
    output = subprocess.check_output([out / name], cwd=out, timeout=5)
    (out / (name + ".txt")).write_bytes(output)
    if output.split() != b"1 2 3 4 5".split():
        raise RuntimeError((name, output))
    print(name, *output.decode().split())
