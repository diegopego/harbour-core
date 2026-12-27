"""Compare project workflow costs on a deliberately small common projection."""
from collections import defaultdict
import json
import os
from pathlib import Path
import platform
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
import sys
from time import perf_counter, sleep

from project import LAB, ROOT, fixture, manifest, run_build
from projection import reference_projection
from summaries import materialize

QUESTIONS = [("independent", "IndependentProfile"), ("middle", "MyFunc"), ("main", "Main")]
VARIANTS = ("control", "off", "A", "B", "C")


def cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def footprint(area):
    return sum(path.stat().st_size for path in area.rglob("*") if path.is_file())


def measured(command, stats):
    start = perf_counter()
    result = subprocess.run(["/usr/bin/time", "-f", "%U %S %M", "-o", stats, *command],
                            capture_output=True, check=True, timeout=120)
    elapsed = (perf_counter() - start) * 1000
    user, system, rss = stats.read_text().split()
    return json.loads(result.stdout), {"ms": round(elapsed, 3), "bytes": len(result.stdout),
                                      "cpu_ms": (float(user) + float(system)) * 1000, "rss_kib": int(rss)}


def sample(area, cli, native, variant):
    fixture(area)
    work = area / "work"
    state = area.with_name(area.name + "-reference-state")
    db = area / "facts.db"
    stats = area / "time.txt"
    hbmk = ROOT / "bin/linux/gcc/hbmk2" if variant in ("control", "A") else native
    data = {}
    if variant == "A":
        base = [cli, "--project", area, "--state-dir", state, "--profile", "bench"]
        files = ["main.prg", "middle.prg", "leaf.prg", "independent.prg"]
        _, init = measured([*base, "init", "--mode", "0", "-D", "HBMK_HAS_APP=1",
                            *(arg for name in files for arg in ("--file", name))], stats)
    else:
        init = None

    def ask(question):
        unit, function = question
        if variant == "A":
            answer, trace = measured([*base, "value-flow", "--name", function,
                                      "--details", "--limit", "100"], stats)
            assert answer["next_offset"] is None
            response = reference_projection(answer)
        else:
            response, trace = measured([sys.executable, "-B", LAB / "projection.py", variant, work,
                                        unit, function.upper() + ":0", db], stats)
        return response, trace

    def step(phase, *, alternate=False, ask_first=True):
        active_work = work if not alternate else area / "alternate-work"
        prior_cpu = cpu()
        start = perf_counter()
        proc, build = run_build(area, hbmk, active_work, alternate=alternate, analysis=variant in ("B", "C"))
        assert proc.returncode == 0, build["trace"]
        record = {"build_ms": round(build["ms"], 3), "build_cpu_ms": round((cpu() - prior_cpu) * 1000, 3),
                  "compiled": build["compiled"], "harbour_jobs": build["trace"].count("Harbour compiler command"),
                  "c_jobs": build["trace"].count("C/C++ compiler command")}
        if variant in ("B", "C"):
            before_receipt = perf_counter()
            manifest(area, active_work, build)
            record["receipt_ms"] = round((perf_counter() - before_receipt) * 1000, 3)
            record["transport_bytes"] = sum((active_work / (name + ".c.hbci8b")).stat().st_size
                                            for name in build["compiled"])
        if variant == "C":
            t = perf_counter()
            update = materialize(active_work, db)
            record["persist_ms"] = round((perf_counter() - t) * 1000, 3)
            record["summary"] = {key: len(update[key]) for key in ("invalidated", "reused", "collected", "reused_units")}
            record["analysis_disk_bytes"] = db.stat().st_size
        if variant == "A":
            prefix = base
            if alternate:
                prefix = [*base[:-1], "bench-alternate"]
                _, profile_init = measured([*prefix, "init", "--mode", "0", "-D", "HBMK_HAS_APP=1", "-D", "ALTERNATE",
                                            *(arg for name in files for arg in ("--file", name))], stats)
                record["profile_init_ms"] = profile_init["ms"]
            if phase == "provider":
                files[2] = "alternate.prg"
                _, reconfigured = measured([*prefix, "init", "--replace", "--mode", "0", "-D", "HBMK_HAS_APP=1",
                                           *(arg for name in files for arg in ("--file", name))], stats)
                record["profile_init_ms"] = reconfigured["ms"]
            slot = "index" if phase == "cold" or alternate else "update"
            answer, acquisition = measured([*prefix, slot], stats)
            record["acquisition"] = acquisition
            record["collected"] = answer["summary"]["collected"]
            record["analysis_disk_bytes"] = footprint(state)
        if variant == "B":
            record["analysis_disk_bytes"] = sum(path.stat().st_size for path in active_work.glob("*.hbci8b"))
        record["workflow_ms"] = round((perf_counter() - start) * 1000, 3)
        if ask_first and variant in ("A", "B", "C") and not alternate:
            record["answer"], record["first"] = ask(QUESTIONS[0])
            record["first_end_to_end_ms"] = round((perf_counter() - start) * 1000, 3)
        data[phase] = record

    step("cold")
    step("warm")
    if variant in ("A", "B", "C"):
        batches = {}
        for name, queries in (("repeated", [QUESTIONS[0]] * 100),
                              ("varied", [QUESTIONS[i % len(QUESTIONS)] for i in range(100)])):
            samples, responses = [], {}
            for question in queries:
                answer, timing = ask(question)
                responses.setdefault(question[1], answer)
                assert responses[question[1]] == answer
                samples.append(timing)
            batches[name] = {"answers": responses, "samples": samples}
        data["queries"] = batches
    leaf = area / "leaf.prg"
    # Timestamp separation is outside measurement and applies to every variant.
    sleep(1.05)
    leaf.write_text(leaf.read_text().replace("+ 1", "+ 2"))
    step("body_no_query", ask_first=False)
    sleep(1.05)
    leaf.write_text("// displacement\n" + leaf.read_text())
    step("position")
    sleep(1.05)
    header = area / "profile.ch"
    header.write_text(header.read_text().replace("VALUE 1", "VALUE 3"))
    step("header")
    sleep(1.05)
    leaf.write_text(leaf.read_text().replace("RETURN p + 2", "RETURN 7"))
    step("propagation")
    sleep(1.05)
    leaf.write_text(leaf.read_text().replace("( p )", "( p, second )"))
    step("signature")
    if variant not in ("B", "C"):
        # The official timestamp coordinator does not relink on removal alone.
        # Keep the old product separately and request the edited membership.
        (work / "app").rename(work / "app.before-provider")
    leaf.rename(area / "alternate.prg")
    hbm = area / "app.hbm"
    hbm.write_text(hbm.read_text().replace("leaf.prg", "alternate.prg"))
    step("provider")
    step("profile", alternate=True, ask_first=False)
    return {"setup": init, "phases": data}


def benchmark(area, cli, native, count):
    area.mkdir()
    observations = defaultdict(list)
    for i in range(count):
        rotation = VARIANTS[i % len(VARIANTS):] + VARIANTS[:i % len(VARIANTS)]
        for variant in rotation:
            print(f"sample {i + 1}/{count} {variant}", file=sys.stderr, flush=True)
            trial = sample(area / f"{variant}-{i}", cli, native, variant)
            observations[variant].append(trial)
            (area / "checkpoint.json").write_text(json.dumps(observations))
        baseline = observations["A"][-1]["phases"]
        for variant in ("B", "C"):
            observed = observations[variant][-1]["phases"]
            for mode in ("repeated", "varied"):
                assert observed["queries"][mode]["answers"] == baseline["queries"][mode]["answers"]
            for phase in ("cold", "warm", "position", "header", "propagation", "signature", "provider"):
                assert observed[phase]["answer"] == baseline[phase]["answer"], (phase, variant)
    machine = {"platform": platform.platform(), "cpu_count": os.cpu_count(),
               "python": sys.version.split()[0], "parallel_jobs": 2, "os_page_cache": "unflushed"}
    return {"machine": machine, "order": list(VARIANTS), "samples": observations}


if __name__ == "__main__":
    area, cli, native = map(lambda arg: Path(arg).absolute(), sys.argv[1:4])
    print(json.dumps(benchmark(area, cli, native, int(sys.argv[4])), separators=(",", ":")))
