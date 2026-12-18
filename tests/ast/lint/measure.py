"""Run from repo root. Use a fresh build directory for the Linux/GCC benchmark."""
from pathlib import Path
import json
import random
import re
import statistics
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hbp_profile import BIN, discover

ROOT = HERE.parents[2]
work = Path(sys.argv[1]).resolve()
rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 11
rng = random.Random(74)
names = ["off", "facts", "direct", "module", "block", "worker"]


def batch(folder, jobs, variant=""):
    path = work / "jobs.json"
    out = work / "result.json"
    path.write_text(json.dumps(jobs))
    out.unlink(missing_ok=True)
    exe = work / variant / "bench"
    subprocess.run([exe, path, out], cwd=folder, check=True, timeout=180,
                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    rows = json.loads(out.read_bytes())
    assert len(rows) == len(jobs)
    return rows


def measure(folder, modules, options, stress=False):
    modes = list(range(6))
    schedule = [modes] + [rng.sample(modes, len(modes)) for _ in range(rounds)]
    jobs = []
    outputs = {}
    for i, module in enumerate(modules):
        output = work / f"control{i}.hrb"
        args = [module, *options, "-gh", "-q0"]
        output.unlink(missing_ok=True)
        subprocess.run([BIN / "harbour", *args, "-o" + str(output)], cwd=folder,
                       check=True, stdout=subprocess.DEVNULL)
        outputs[i] = output.read_bytes()
    for schedule_row in schedule:
        for mode in schedule_row:
            for i, module in enumerate(modules):
                output = work / f"{mode}-{i}.hrb"
                output.unlink(missing_ok=True)
                jobs.append([mode, [module, *options, "-gh", "-q0", "-o" + str(output)]])
    size = len(modules)
    controls = {}
    for variant in ("plain", "wide"):
        controls[variant] = batch(folder, [job for job in jobs if job[0] == 0], variant)
        for i in range(size):
            file = work / f"0-{i}.hrb"
            assert file.read_bytes() == outputs[i]
            file.unlink()
    rows = iter(batch(folder, jobs))
    for mode in modes:
        for i in range(size):
            assert (work / f"{mode}-{i}.hrb").read_bytes() == outputs[i], (mode, modules[i])
    timings = {name: [] for name in [*controls, *names]}
    reference = {}
    for cycle, schedule_row in enumerate(schedule):
        if cycle:
            for key, series in controls.items():
                timings[key].append(sum(row[0] for row in series[cycle*size:(cycle+1)*size])/1000)
        for mode in schedule_row:
            elapsed = 0
            for i in range(size):
                us, count, unknown, hits = next(rows)
                elapsed += us
                if mode >= 2:
                    result = count, unknown, hits
                    assert reference.setdefault(i, result) == result, (modules[i], names[mode])
            if cycle:
                timings[names[mode]].append(elapsed/1000)
    totals = [sum(f(r) for r in reference.values()) for f in
              (lambda r: r[0], lambda r: r[1], lambda r: len(r[2]))]
    if stress:
        assert totals == [10000, 0, 5000], totals
    print(folder.name, size, "PRGs, known/unknown/hits", totals,
          {k: round(statistics.median(v), 3) for k, v in timings.items()}, flush=True)
    return timings, reference


def regression():
    folder = ROOT / "utils/hbtest"
    modules = [m for m in (folder/"hbtest.hbp").read_text().splitlines() if m.endswith(".prg")]
    sources = [work / Path(m).with_suffix(".c") for m in modules]
    batch(folder, [[3, [m, "-n", "-q0", "-w3", "-es2", "-kmo", "-i"+str(ROOT/"include"),
                        "-o"+str(c)]] for m, c in zip(modules, sources)])
    exe = work / "native-tests"
    subprocess.run([BIN/"hbmk2", *sources, folder/"rt_miscc.c", "-gtstd", "-quiet", "-q0", "-o"+str(exe)],
                   cwd=work, check=True)
    result = subprocess.check_output([exe], cwd=work, timeout=60, stdin=subprocess.DEVNULL)
    assert re.search(rb"Test calls failed:\s+0\b", result), result[-500:]
    print(result[-230:].decode(errors="replace"), flush=True)


regression()
demo = HERE.parent / "hooks"
control = work / "control.prg"
control.write_text("PROCEDURE Test( n )\n n = 1\n n := 1\n IF n = 1\n n = n == 2\n ENDIF\n RETURN\n")
loop = work / "loop.prg"
loop.write_text("PROCEDURE Test( n )\n FOR n = 1 TO 2\n NEXT\n FOR n := 1 TO 2\n NEXT\n RETURN\n")
fixtures = ["orders.prg", "payments.prg", str(control), str(loop)]
cases = batch(demo, [[mode, [f, "-n", "-gh", "-q0", "-o"+str(work/"fixture.hrb")]]
                     for mode in range(2, 6) for f in fixtures])
for i in range(0, len(cases), len(fixtures)):
    assert cases[i][1:] == [2, 0, [["business.ch", 1, 101]]], cases[i]
    assert cases[i+1][1:] == [1, 0, [["business.ch", 1, 101]]], cases[i+1]
    assert cases[i+2][1:] == [3, 0, [[str(control), 2, 3], [str(control), 5, 3]]], cases[i+2]
    assert cases[i+3][1:] == [2, 0, [[str(loop), 2, 7]]], cases[i+3]
print("OK physical origins, both forms of comparison and FOR", flush=True)
results = {}
for project in ("tests/ast/ppmatch/projeto/loja.hbp", "contrib/hbtip/hbtip.hbp",
                "contrib/hbhttpd/hbhttpd.hbp", "extras/hbxlsxml/hbxlsxml.hbp",
                "extras/httpsrv/uhttpd.hbp", "contrib/xhb/xhb.hbp"):
    path = ROOT / project
    profile = discover(path)
    results[path.stem], _ = measure(path.parent, profile.modules,
                                   [*profile.options, *("-i"+str(p) for p in profile.includes)])
stress = work / "stress.prg"
stress.write_text("PROCEDURE Test( n )\n" + " n = 1\n n := 2\n" * 5000 + " RETURN\n")
results["stress"], _ = measure(work, [stress.name], ["-n"], True)
(work/"times.json").write_text(json.dumps(results, indent=2))
