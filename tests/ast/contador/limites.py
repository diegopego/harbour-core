"""Reproduce PP limits with the Harbour CLI and its bundled standard rules."""
import argparse
from pathlib import Path
import shutil
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("bin", type=Path)
parser.add_argument("out", type=Path)
args = parser.parse_args()
compiler = args.bin.resolve() / "harbour"
out = args.out.resolve()
out.mkdir()
here = Path(__file__).resolve().parent
shutil.copyfile(here / "contar.ch", out / "contar.ch")


def check(name, data, error=None, flags=(), marker=None, count=None):
    source = name + ".prg"
    (out / source).write_text(data)
    result = subprocess.run([compiler, source, "-n", "-q0", "-gh", "-p", "-p+", *flags],
                            cwd=out, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
    (out / (name + ".log")).write_bytes(result.stdout)
    if bool(result.returncode) != bool(error) or (error and error.encode() not in result.stdout):
        raise RuntimeError((name, result.returncode, result.stdout))
    trace = (out / (name + ".ppt")).read_text()
    if count is not None and trace.count(marker) != count:
        raise RuntimeError((name, marker, trace.count(marker), count))
    print(name, error or "OK")
    return trace


chain = """#define A B
#define B C
#define C 1
FUNCTION F()
   RETURN A
"""
check("space", "#pragma RECURSELEVEL 2048\n" + chain, "E0024")
check("equal", "#pragma RECURSELEVEL=2\n" + chain, "E0020")
check("paren", "#pragma RECURSELEVEL(3)\n" + chain)
check("cli", chain, "E0020", ("-r:2",))
check("override", "#pragma RECURSELEVEL(3)\n" + chain, flags=("-r:2",))
check("ignored", chain, flags=("-r=2",))

for n in (4096, 4097):
    data = "#define V 1\nFUNCTION F()\n   RETURN {" + ",".join(["V"] * n) + "}\n"
    check("array" + str(n), data, "E0020" if n > 4096 else None, marker="#define >1<", count=n)
    if n == 4097:
        check("raised", "#pragma RECURSELEVEL(4097)\n" + data, marker="#define >1<", count=n)

blocks = "#if V\n#endif\n" * 3
check("conditions", "#pragma RECURSELEVEL(2)\n#define V 1\n" + blocks +
      "PROCEDURE Main()\n   RETURN\n", "E0020", marker="#define >1<", count=3)
check("reset", "#pragma RECURSELEVEL(2)\n#define V 1\nPROCEDURE Main()\n" +
      blocks.replace("#endif\n", "#endif\n   OutStd( 1 )\n") + "   RETURN\n")

for n, limit, extra, error in ((8, 8, False, "E0022"), (8, 9, False, None),
                                (129, 8192, False, None), (130, 8192, False, "E0021"),
                                (130, 8192, True, None)):
    data = (f"#pragma RECURSELEVEL({limit})\n" + ("#xtranslate NUNCAUSADO => 0\n" if extra else "") +
            "#xtranslate REDUZIR Z => REDUZIR\n#xcommand REDUZIR => OutStd( 1 )\n"
            "PROCEDURE Main()\n   REDUZIR" + " Z" * n + "\n   RETURN\n")
    check(f"reduce_{n}_{limit}_{int(extra)}", data, error, marker="#xtranslate >REDUZIR<", count=n)

counter = (here / "separador.prg").read_text()
check("counter", "#pragma RECURSELEVEL(3)\n" + counter)
check("cycle", "#pragma RECURSELEVEL(8192)\n" + counter.replace("=> ; GRAVAR", "=> GRAVAR"), "E0020")
