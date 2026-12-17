"""Run from any directory with a Linux Harbour build. Keep raw evidence in a new directory."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("bin", type=Path, help="directory containing harbour and hbmk2")
parser.add_argument("out", type=Path, help="new directory for evidence")
args = parser.parse_args()
tools = args.bin.resolve()
root = args.out.resolve()
root.mkdir()
here = Path(__file__).resolve().parent
src = (here / "prova.prg").read_text()
head = src.split('   #include "switch.ch"')[0]
tail = src[src.index("   RETURN"):]
(root / "build.txt").write_bytes(subprocess.run([tools / "harbour", "-build"],
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10).stdout)


def run(name, source, names, flags=(), diagnostic=None):
    folder = root / name
    folder.mkdir()
    for ch in ("switch.ch", "use.ch"):
        shutil.copyfile(here / ch, folder / ch)
    (folder / "prova.prg").write_text(source)
    cmd = [tools / "harbour", "prova.prg", "-n", "-q0", "-w3", "-gh", "-p", "-p+", *flags]
    res = subprocess.run(cmd, cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
    (folder / "compiler.txt").write_bytes(res.stdout)
    if diagnostic:
        if diagnostic not in res.stdout or bool(res.returncode) != diagnostic.startswith(b"E"):
            raise RuntimeError((name, res.stdout))
        if res.returncode:
            print(name, diagnostic.decode())
            return
    elif res.returncode or res.stdout.strip():
        raise RuntimeError((name, res.stdout))
    ppo = (folder / "prova.ppo").read_text()
    calls = re.findall(r"OutStd\(\s*(\w+)\(", ppo)
    if calls != names:
        raise RuntimeError((name, calls))
    ppt = (folder / "prova.ppt").read_text()
    if name in ("normal", "outro"):
        if ppo.count('#line 1 "use.ch"') != 2 or ppt.count("use.ch(1) >MOSTRAR<") != 2:
            raise RuntimeError(name)
        for target in names[1:]:
            if ("#xcommand >#undef DESTINO ; #define DESTINO " + target + "<") not in ppt:
                raise RuntimeError((name, target))
    if name in ("comando", "expressao"):
        if (ppt.index(">LER()<") < ppt.index(">TROCAR Dois<")) != (name == "expressao"):
            raise RuntimeError(name)
    subprocess.run([tools / "hbmk2", "prova.prg", "-gtstd", "-q0", "-quiet", *flags],
                   cwd=folder, check=True, timeout=40)
    out = subprocess.check_output([folder / "prova"], cwd=folder, timeout=5)
    (folder / "stdout.txt").write_bytes(out)
    if list(map(int, out.split())) != [{"Um": 1, "Dois": 2, "Tres": 3}[x] for x in names]:
        raise RuntimeError((name, out))
    print(name, *calls, "=>", *out.decode().split(), (diagnostic or b"").decode())


run("normal", src, ["Um", "Dois", "Um"])
run("outro", src, ["Um", "Tres", "Um"], ["-dOUTRO"])
# Remove the initial MOSTRAR so that the first LER() in the trace is the one under test.
start = head.split("   MOSTRAR")[0]
for case, second, target in [("comando", "MOSTRAR", "Dois"),
                             ("expressao", "OutStd( LER(), hb_eol() )", "Um"),
                             ("direto", "OutStd( DESTINO(), hb_eol() )", "Um")]:
    run(case, start + "   TROCAR Dois ; " + second + "\n   MOSTRAR\n" + tail, [target, "Dois"])
simple = start + "   TROCAR Dois\n   MOSTRAR\n" + tail
run("separado", simple, ["Dois"])
run("sem_undef", simple.replace("#undef DESTINO ; ", ""), ["Dois"], diagnostic=b"W0002")
run("continuacao", simple.replace("; #define", ";\n   #define"), [], diagnostic=b"E0016")
run("duplo", simple.replace("; #define", ";;\n   #define"), ["Dois"])
