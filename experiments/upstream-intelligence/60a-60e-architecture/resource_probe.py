"""Single-run resource probes kept outside the repeated latency matrix."""
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

from project import ROOT, fixture, run_build


def recorded(area, command, *, trace):
    stats = area / "time.txt"
    log = area / "system-calls.log"
    wrapped = ["/usr/bin/time", "-f", "%e %U %S %M", "-o", stats, *command]
    if trace:
        wrapped = ["strace", "-f", "-qq", "-e", "trace=execve,openat,clone,clone3,vfork,fork",
                   "-o", log, *wrapped]
    proc = subprocess.run(wrapped, capture_output=True, text=True, timeout=20 if trace else 90)
    if proc.returncode != 0:
        raise ValueError(proc.stderr or proc.stdout or proc.returncode)
    wall, user, system, rss = stats.read_text().split()
    result = {"wall_ms": float(wall) * 1000, "cpu_ms": (float(user) + float(system)) * 1000,
              "rss_kib": int(rss)}
    if trace:
        data, interrupted = [], {}
        for line in log.read_text().splitlines():
            pid, _, call = line.partition(" ")
            if call.endswith("<unfinished ...>"):
                interrupted[pid] = call.removesuffix("<unfinished ...>")
            elif " resumed>" in call:
                before = interrupted.pop(pid, "")
                data.append((pid, before + call.split(" resumed>", 1)[1]))
            else:
                data.append((pid, call))
        reads = [line for _, line in data if
                 re.search(r'openat\(.*"[^"]+\.(?:prg|ch)",.*O_RDONLY', line, re.I)
                 and re.search(r" = \d+", line)]
        result["successful_source_and_header_opens"] = len(reads)
        result["prg_opens"] = sum(bool(re.search(r'\.prg"', line, re.I)) for line in reads)
        executed = [(pid, Path(match[1]).name) for pid, line in data
                    if (match := re.search(r'execve\("([^"]+)".* = 0$', line))]
        result["successful_execs"] = len(executed)
        result["distinct_exec_pids"] = len({pid for pid, _ in executed})
        result["executables"] = dict(sorted(Counter(name for _, name in executed).items()))
        result["thread_creation_requests"] = sum("CLONE_THREAD" in line and " = -" not in line
                                                  for _, line in data)
        result["scope"] = "traced process tree including probe and GNU time"
    return result, proc.stdout


def probe(area, cli, native, trace):
    fixture(area)
    probe_script = Path(__file__).resolve()
    records = {"jobs": 2, "build_scope": "Harbour frontend only" if trace else "full build"}
    for variant, executable in (("official", ROOT / "bin/linux/gcc/hbmk2"),
                                ("off", native), ("B", native)):
        record, _ = recorded(area, [sys.executable, "-B", probe_script, "build", area, executable,
                                    variant, "frontend" if trace else "full"], trace=trace)
        records[variant] = record
    state = area.with_name(area.name + "-state")
    prefix = [cli, "--project", area, "--state-dir", state, "--profile", "probe"]
    subprocess.run([*prefix, "init", "--mode", "0", "-D", "HBMK_HAS_APP=1",
                    *(arg for name in ("main", "middle", "leaf", "independent")
                      for arg in ("--file", name + ".prg"))], capture_output=True, check=True)
    records["A_acquisition"], raw = recorded(area, [*prefix, "index", "--details"], trace=trace)
    answer = json.loads(raw)
    records["A_acquisition"]["details"] = {
        key: answer[key] for key in answer if key not in
        ("units", "project", "storage", "collection", "diagnostics", "rows")
    }
    if "units" in answer:
        records["A_acquisition"]["metrics"] = [
            {key: value for key, value in unit.items() if "_ms" in key or "_bytes" in key or key == "result"}
            for unit in answer["units"]
        ]
    return records


if __name__ == "__main__":
    if sys.argv[1] == "build":
        area, hbmk = map(Path, sys.argv[2:4])
        variant = sys.argv[4]
        proc, session = run_build(area, hbmk, area / variant, analysis=variant == "B",
                                  compiler_only=sys.argv[5] == "frontend")
        if proc.returncode:
            raise SystemExit(session["trace"])
    else:
        area, hbci, hbmk = map(Path, sys.argv[1:4])
        print(json.dumps(probe(area, hbci, hbmk, "--trace" in sys.argv[4:]), indent=2))
