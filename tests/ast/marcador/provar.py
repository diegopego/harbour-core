"""Exercise <@> using the Harbour CLI. Keep source, traces and outputs in a new directory."""
import argparse
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("bin", type=Path)
parser.add_argument("out", type=Path)
parser.add_argument("--fox", type=Path, help="directory containing hbfoxpro.ch")
args = parser.parse_args()
tools = args.bin.resolve()
out = args.out.resolve()
out.mkdir()
here = Path(__file__).resolve().parent


def check(name, source, expected, *markers, error=None, includes=()):
    folder = out / name
    folder.mkdir()
    (folder / "test.prg").write_text(source)
    flags = ["test.prg", "-q0", "-w3", "-es2", *includes]
    result = subprocess.run([tools / "harbour", *flags, "-n", "-gh", "-l", "-p", "-p+"],
                            cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
    (folder / "compiler.log").write_bytes(result.stdout)
    if bool(result.returncode) != bool(error) or (error and error not in result.stdout):
        raise RuntimeError((name, result.stdout))
    trace = (folder / "test.ppt").read_text()
    if not all(marker in trace for marker in markers):
        raise RuntimeError((name, trace[:400]))
    if error:
        print(name, error.decode())
        return
    if "<@>" in (folder / "test.ppo").read_text():
        raise RuntimeError(name)
    subprocess.run([tools / "hbmk2", *flags, "-gtstd", "-quiet"], cwd=folder, check=True, timeout=45)
    output = subprocess.check_output([folder / "test"], cwd=folder, timeout=5)
    (folder / "stdout.txt").write_bytes(output)
    if output.strip() != expected:
        raise RuntimeError((name, output))
    print(name, expected.decode())
    return (folder / "test.hrb").read_bytes()


command = (here / "marca.prg").read_text()
control = check("controle", command.split("\n", 1)[1], b"42")
marked = check("comando", command, b"42", "#xcommand >FUNCTION Dobro( n )<@>")
check("circular", command.replace(" <@>", ""), None, error=b"E0022")
translate = (here / "meio.prg").read_text()
middle = check("meio", translate, b"42", "Dobro<@> ( 21 )", "Dobro<@> ( n )")
check("fim", translate.replace("Dobro <@> ( <x> )", "Dobro( <x> ) <@>"), None,
      "Dobro( 21 )<@>", error=b"E0021")
if not control == marked == middle:
    raise RuntimeError("different HRBs with -l")
step = (here / "passo.prg").read_text()
check("passo", step, b"1", "<@> GRAVAR")
check("separador", step.replace("<@>", ";"), b"2", "#define CONTADOR ( 1 + 1 )")
if args.fox:
    check("fox", (here / "fox.prg").read_text(), b"3", "<@> PRIVATE", "lista[ 3 ]",
          includes=("-i" + str(args.fox.resolve()),))
