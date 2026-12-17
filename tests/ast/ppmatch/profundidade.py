"""Measure complete hbpp invocations. Also compile and run the 100-level cases."""
import argparse
import csv
from pathlib import Path
import shutil
from statistics import median
import subprocess
from time import perf_counter_ns

def sequences(n, flat):
    start = '#include "blocos.ch"\nPROCEDURE Main()\n'
    def enter(i):
        return f"BEGIN SEQUENCE NAMED B{i}\nESTADO\n"
    def leave(i):
        return f"ESTADO\nEND SEQUENCE NAMED B{i}\n"
    order = list(range(1, n + 1))
    if flat:
        body = "".join(enter(i) + leave(i) for i in order)
    else:
        body = "".join(map(enter, order)) + "".join(map(leave, reversed(order)))
    return start + body + "VERIFICAR BLOCOS\nRETURN\n"


def matches(n, flat):
    start = '#include "resultado.ch"\nPROCEDURE Main()\n'
    start += "".join(f'LOCAL r{i} := NOVO Resultado Sucesso( {i} )\n' for i in range(1, n + 1))
    def enter(i):
        return f"MATCH r{i} AS Resultado\nRAMO Sucesso\nOutStd( {i}, hb_eol() )\n"
    def leave(i):
        return f'RAMO Falha\nOutStd( "erro" )\nEND MATCH\n'
    order = list(range(1, n + 1))
    if flat:
        body = "".join(enter(i) + leave(i) for i in order)
    else:
        body = "".join(map(enter, order)) + "".join(map(leave, reversed(order)))
    return start + body + "RETURN\n"


parser = argparse.ArgumentParser()
parser.add_argument("bin", type=Path)
parser.add_argument("out", type=Path)
args = parser.parse_args()
tools, out = args.bin.resolve(), args.out.resolve()
out.mkdir()
here = Path(__file__).resolve().parent
shutil.copyfile(here.parent / "ppblocks/blocos.ch", out / "blocos.ch")
for ch in here.glob("*.ch"):
    shutil.copyfile(ch, out / ch.name)
with (out / "tempos.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["case", "median_ms"] + [f"ms_{i+1}" for i in range(15)])
    for kind, generate in [("seq", sequences), ("match", matches)]:
        for n in (1, 10, 50, 100, 200):
            for flat in (False, True):
                stem = f"{kind}{n}" + ("_flat" if flat else "")
                src = stem + ".prg"
                (out / src).write_text(generate(n, flat))
                cmd = [tools / "hbpp", src, "-q2", "-w"]
                subprocess.run(cmd, cwd=out, check=True, timeout=10)
                times = []
                for _ in range(15):
                    start = perf_counter_ns()
                    subprocess.run(cmd, cwd=out, check=True, timeout=10, capture_output=True)
                    times.append(round((perf_counter_ns() - start) / 1e6, 3))
                writer.writerow([stem, median(times), *times])
                print(stem, median(times))
                if n == 100 and not flat:
                    subprocess.run([tools / "hbmk2", src, "-quiet", "-q0", "-gtstd", "-w3", "-es2"],
                                   cwd=out, check=True, timeout=40)
                    output = subprocess.check_output([out / stem], cwd=out, timeout=5)
                    (out / (stem + ".txt")).write_bytes(output)
                    order = list(range(1, n + 1))
                    expected = ([str(i) for i in order] if kind == "match" else
                                [f"B{i} CORPO" for i in order + order[::-1]])
                    if output.decode().split() != " ".join(expected).split():
                        raise RuntimeError(stem)
                    if kind == "match":
                        bad = generate(n, False).replace('RAMO Falha\nOutStd( "erro" )\n', "", 1)
                        (out / "falha100.prg").write_text(bad)
                        proc = subprocess.run([tools / "hbpp", "falha100.prg", "-q2"], cwd=out,
                                              capture_output=True, timeout=10)
                        (out / "falha100.log").write_bytes(proc.stdout + proc.stderr)
                        if not proc.returncode or b"falta Falha em r100" not in proc.stdout + proc.stderr:
                            raise RuntimeError(proc)
