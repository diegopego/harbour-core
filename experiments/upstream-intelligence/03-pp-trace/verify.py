"""Orquestra o PP nativo, lê eventos explícitos e avalia o gabarito."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys
import time

LAB = Path(__file__).resolve().parent
OLD = LAB.parent / "02-pp-origin"
ROOT, TMP = map(Path, sys.argv[1:])
INCLUDE = ROOT / "include"
BIN = ROOT / "bin/linux/gcc"
LIB = ROOT / "lib/linux/gcc"
OFFICIAL = "4b1fbdf964b8520ccd3a03d710512e50df682f53"
CORE = ROOT / "src/pp/ppcore.c"
MODES = ("official", "copy", "output", "physical")
TARGETS = {b"TICK": "T", b"LEFTHIT": "L", b"RIGHTHIT": "R", b"LEFTALT": "A"}


def run(args, cwd=TMP, *, env=None, check=True, tag=None):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, timeout=90)
    if tag:
        (cwd / (tag + ".stdout")).write_bytes(result.stdout)
        (cwd / (tag + ".stderr")).write_bytes(result.stderr)
    if check and result.returncode:
        raise RuntimeError(f"{Path(args[0]).name} ({cwd.name}): "
                           f"{result.returncode}\n{result.stderr.decode(errors='replace')}"
                           f"\n{result.stdout.decode(errors='replace')}")
    return result


def git(*args):
    return run(["git", "-C", ROOT, *args]).stdout


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot():
    ignored = git("ls-files", "--others", "--ignored", "--exclude-standard", "-z")
    hashes = {}
    for name in ignored.split(b"\0"):
        if not name:
            continue
        path = ROOT / os.fsdecode(name)
        if path.is_symlink():
            hashes[name] = os.readlink(path)
        elif path.is_file():
            hashes[name] = digest(path.read_bytes())
    return git("status", "--porcelain=v1", "--ignored", "-z"), hashes


def tool_metadata():
    paths = [LIB / f"lib{name}.a" for name in ("hbpp", "hbcommon", "hbnortl")]
    paths.extend(p for p in (BIN / "harbour", BIN / "hbmk2", INCLUDE / "hbverbld.h")
                 if p.is_file())
    if (BIN / "hbmk2").is_file():
        paths.extend(sorted(set(LIB.glob("*.a")) - set(paths)))
    assert git("diff", "--name-only", OFFICIAL, "--", "src", "include", "config") == b""
    assert git("hash-object", CORE) == git("rev-parse", f"{OFFICIAL}:src/pp/ppcore.c")
    debug = []
    if shutil.which("gdb") and (BIN / "harbour").is_file():
        result = run(["gdb", "-nx", "-batch", "-iex", "set debuginfod enabled off",
                      "-ex", "info line hb_pp_matchResultAdd", BIN / "harbour"], check=False)
        debug = (result.stdout + result.stderr).decode().splitlines()
    return {
        "official_commit": OFFICIAL,
        "ppcore_git_blob": git("hash-object", CORE).decode().strip(),
        "ppcore_sha256": digest(CORE.read_bytes()),
        "gcc": run(["gcc", "-dumpfullversion"]).stdout.decode().strip(),
        "build_flags": ["-std=gnu99", "-O2", "-g0", "-Wall", "-Wextra", "-Werror"],
        "harbour_build": run([BIN / "harbour", "-build"]).stdout.decode().splitlines()
        if (BIN / "harbour").is_file() else None,
        "hbmk2_version": run([BIN / "hbmk2", "-version"]).stdout.decode().splitlines()
        if (BIN / "hbmk2").is_file() else None,
        "gdb_info_line": debug,
        "available_inputs_sha256": {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in paths},
    }


def build():
    patched = CORE
    ownership = {}
    flags = ["-O2", "-g0", "-Wall", "-Wextra", "-Werror", f"-I{INCLUDE}"]
    for mode in (*MODES, "archive"):
        obj = None
        if mode != "archive":
            if mode != "official":
                previous, patched = patched, TMP / f"{mode}.c"
                run(["patch", "--fuzz=0", "--batch", "-s", "-o", patched,
                     previous, LAB / f"{mode}.patch"])
            obj = TMP / f"{mode}.o"
            defines = {"output": ["-DUP03_OUTPUT"],
                       "physical": ["-DUP03_OUTPUT", "-DUP03_PHYSICAL"]}
            run(["gcc", "-std=gnu99", *flags, f"-I{LAB}", *defines.get(mode, []),
                 "-c", patched, "-o", obj])
        link_map = TMP / f"{mode}.map"
        result = run(["gcc", "-std=c99", *flags, OLD / "probe.c", *([obj] if obj else []),
                      f"-L{LIB}", "-lhbpp", "-lhbnortl", "-lhbcommon", "-lm", "-lrt",
                      f"-Wl,-Map,{link_map},--trace-symbol=hb_pp_tokenGet",
                      "-o", TMP / mode], tag=f"link-{mode}")
        provider = str(obj) if obj else f"{LIB}/libhbpp.a(ppcore.o)"
        assert f"{provider}: definition of hb_pp_tokenGet".encode() in result.stderr
        assert (f"{LIB}/libhbpp.a(ppcore.o)" in link_map.read_text()) == (obj is None)
        ownership[mode] = obj.name if obj else "libhbpp.a(ppcore.o)"
    return ownership


def edit(files, file, start, old, new):
    data = files[file]
    end = start + len(old.encode())
    assert data[start:end] == old.encode(), (file, start, old)
    return {**files, file: data[:start] + new.encode() + data[end:]}


def region(case, key):
    start, word, *name = case["regions"][key]
    return (name[0] if name else case["unit"], start, start + len(word.encode()), word)


def fixture_files(case):
    files = {p.name: p.read_bytes() for folder in (OLD / "fixtures", LAB / "fixtures")
             for p in folder.iterdir() if p.suffix in (".prg", ".ch")}
    unit = case["unit"]
    if "source" in case:
        files[unit] = files[case["source"]]
    if case.get("crlf"):
        files[unit] = files[unit].replace(b"\n", b"\r\n")
    for filename, start, old, new in case.get("edits", ()):
        files = edit(files, filename, start, old, new)
    for key in case["regions"]:
        filename, start, end, word = region(case, key)
        assert files[filename][start:end] == word.encode(), (unit, key)
    return files


def materialize(directory, files):
    directory.mkdir()
    for filename, data in files.items():
        (directory / filename).write_bytes(data)


def probe(mode, directory, case):
    events = directory / f"{mode}.events"
    events.write_bytes(b"")
    args = [TMP / mode, INCLUDE, "-", case["unit"], f"{mode}.ppo", f"{mode}.ppt",
            *case.get("defines", ())]
    result = run(args, directory, env={**os.environ, "UP03_EVENTS": str(events)},
                 tag=mode, check=False)
    public = {key: (directory / f"{mode}.{key}").read_bytes() for key in ("ppo", "ppt")}
    public.update(tsv=result.stdout, diagnostics=result.stderr, status=result.returncode)
    return public, events.read_bytes()


def tokens(raw):
    rows = [line.split(b"\t") for line in raw.splitlines() if line.startswith(b"token\t")]
    return [(int(row[1]), int(row[2]), bytes.fromhex(row[-1].decode()) if row[-1] != b"-"
             else b"") for row in rows]


def calls(rows):
    return [(seq, TARGETS[word.upper()])
            for previous, (seq, kind, word), following in zip(rows, rows[1:], rows[2:])
            if kind == 21 and following[1] == 50 and word.upper() in TARGETS
            and previous[2].upper() not in (b"FUNCTION", b"PROCEDURE")]


def emitted_calls(data):
    symbols = re.findall(rb'^\s*\{ "([^"]+)"', data, re.M)
    ops = re.findall(rb'hb_xvmPushFuncSymbol\( symbols \+ (\d+) \);|'
                     rb'if\( hb_xvm(?:Function|Do)\( ', data)
    order = []
    symbol = b""
    for op in ops:
        if op:
            symbol = symbols[int(op)].upper()
        else:
            if symbol in TARGETS:
                order.append(TARGETS[symbol])
            symbol = b""
    return "".join(order)


def compiler(directory, case, public, want):
    unit = case["unit"]
    flags = [f"-i{INCLUDE}", *(f"-d{define}" for define in case.get("defines", ()))]
    evidence = {}
    if (BIN / "harbour").is_file():
        built = run([BIN / "harbour", unit, "-q0", "-n", "-p", "-p+", "-gc3", *flags],
                    directory, tag="harbour")
        for key in ("ppo", "ppt", "c"):
            evidence[key] = (directory / Path(unit).with_suffix("." + key)).read_bytes()
        assert all(evidence[key] == public[key] for key in ("ppo", "ppt")), directory.name
        assert emitted_calls(evidence["c"]) == want, directory.name
        evidence["compiler_stdout"] = built.stdout
        evidence["compiler_stderr"] = built.stderr
    if (BIN / "hbmk2").is_file() and (BIN / "harbour").is_file():
        work = directory / "work"
        work.mkdir()
        run([BIN / "hbmk2", "-quiet", "-gtstd", unit, *flags[1:], "-oobserve",
             f"-workdir={work}"], directory, tag="hbmk2")
        result = run([directory / "observe"], directory, tag="execution").stdout
        assert result.split()[-1].decode() == want, (directory.name, result)
        evidence["execution"] = result
    return evidence


class Trace:
    def __init__(self, data, count, mode):
        self.parents = {}
        self.physical = {}
        self.outputs = {}
        self.expansions = {}
        self.marker_uses = {}
        self.rewrite = []
        self.reuse = 0
        self.freed = set()
        self.copy_count = 0
        live = set()
        seen = set()
        for line in data.decode().splitlines():
            event, *f = line.split("\t")
            if event == "expansion":
                exp = int(f[0])
                assert exp == len(self.expansions) + 1
                self.expansions[exp] = f[1:]
                self.marker_uses[exp] = {}
            elif event == "copy":
                exp, native_index, occurrence, match, source, dest = map(int, f[:6])
                marker = bytes.fromhex(f[6]).decode("utf-8")
                assert exp == len(self.expansions) and source not in self.freed
                assert dest not in seen and source < dest
                binding = (marker, native_index, match)
                uses = self.marker_uses[exp]
                assert uses.setdefault(occurrence, binding) == binding
                seen.update((source, dest))
                live.update((source, dest))
                self.parents[dest] = (source, exp, marker, occurrence)
                self.copy_count += 1
            elif event == "output":
                seq, item = map(int, f)
                assert seq == len(self.outputs) + 1 and (not item or item in live)
                self.outputs[seq] = item
            elif event == "physical":
                item, file, start, end = f
                item = int(item)
                assert item not in seen
                seen.add(item)
                live.add(item)
                self.physical[item] = (file, int(start), int(end))
            elif event in ("free", "rewrite"):
                item = int(f[0])
                live.remove(item)
                self.freed.add(item)
                if event == "rewrite":
                    self.rewrite.append(item)
            elif event == "reuse":
                assert int(f[0]) not in seen
                self.reuse += 1
            else:
                raise AssertionError(event)
        assert not live
        assert len(self.outputs) == (count if mode in ("output", "physical") else 0)

    def ancestry(self, item):
        chain = []
        while item in self.parents:
            item, exp, marker, _ = self.parents[item]
            chain.append([exp, marker])
        return item, chain[::-1]

    def indices(self):
        return [[index for _, index, _ in uses.values()] for uses in self.marker_uses.values()]

    def markers(self):
        return [[marker for marker, _, _ in uses.values()] for uses in self.marker_uses.values()]


def grade(wanted, got):
    assert len(wanted) == len(got)
    return {
        "denominator": len(wanted),
        "correct": sum(actual is not None and actual == expected
                       for expected, actual in zip(wanted, got)),
        "wrong": sum(actual is not None and expected is not None and actual != expected
                     for expected, actual in zip(wanted, got)),
        "unknown": got.count(None),
        "extra": sum(expected is None and actual is not None
                     for expected, actual in zip(wanted, got)),
    }


def physical_expected(case, key):
    return list(region(case, key)[:3]) if isinstance(key, str) else [
        list(region(case, part)[:3]) for part in key]


def study(label, case):
    files = fixture_files(case)
    directory = TMP / label
    materialize(directory, files)
    public, _ = probe("official", directory, case)
    assert public["status"] == 0
    rows = tokens(public["tsv"])
    targets = calls(rows)
    assert "".join(value for _, value in targets) == case["base"]
    compiled = compiler(directory, case, public, case["base"])
    assert probe("archive", directory, case)[0] == public
    expected_intervals = [physical_expected(case, key) for key in case["origins"]]
    verdicts, trace_facts = {}, {}
    counterexample = None
    for mode in MODES[1:]:
        observed, raw = probe(mode, directory, case)
        assert observed == public, (label, mode)
        trace = Trace(raw, len(rows), mode)
        assert trace.markers() == case["markers"], (label, mode, trace.markers())
        lineage = [trace.ancestry(trace.outputs.get(seq, 0)) for seq, _ in targets]
        ids = [item for item, _ in lineage]
        got_chains = [chain or None for _, chain in lineage]
        want_chains = [chain or None for chain in case["chains"]]
        got_intervals = [list(trace.physical[item]) if item in trace.physical else None
                         for item in ids]
        tree = {"origin_ids": ids, "marker_chains": got_chains, "physical": got_intervals}
        if mode == "copy":
            assert not any(ids)
        else:
            assert got_chains == want_chains, (label, mode, tree)
            pairs = [(key, item) for key, item, chain in zip(case["origins"], ids, want_chains)
                     if chain]
            assert all((a == b) == (i == j) for a, i in pairs for b, j in pairs)
        supported = [isinstance(key, str) and key != "literal" and not case.get("physical_unknown")
                     for key in case["origins"]]
        if mode == "physical":
            assert got_intervals == [p if ok else None for p, ok in zip(expected_intervals, supported)], (
                label, got_intervals)
        if mode == "physical" and label == "pair":
            negative = grade(expected_intervals, got_intervals[::-1])
            assert negative == {"denominator": 2, "correct": 0, "wrong": 2, "unknown": 0, "extra": 0}
        else:
            negative = None
        trace_facts[mode] = {
            **tree, "event_bytes": len(raw), "copy_edges": trace.copy_count,
            "reuse_observed": trace.reuse, "rewrites": trace.rewrite,
            "markers": trace.markers(), "native_indices": trace.indices(), "physical_score": grade(expected_intervals, got_intervals),
            "output_score": grade(want_chains, got_chains),
        }
        if negative:
            trace_facts[mode]["swapped_destinations_score"] = negative
        if label == "nested" and mode == "copy":
            assert trace.copy_count == 4 and set(trace.parents) <= trace.freed
            assert b"(concatenate) >LeftHit<" in public["ppt"]
            counterexample = raw.decode().splitlines()
        if label.startswith("pair") and mode == "output":
            trace_facts[mode]["example"] = {
                "targets": [{"public_seq": seq, "value": val, "output_id": trace.outputs[seq],
                             "root_id": item, "chain": chain}
                            for (seq, val), (item, chain) in zip(targets, lineage)],
                "copy_edges": [line for line in raw.decode().splitlines()
                               if line.startswith(("expansion\t", "copy\t"))],
            }
    for key in case["regions"]:
        filename, start, _, word = region(case, key)
        replacement = {"left": "Right", "right": "Alt"}.get(
            key, "RightHit" if word == "LeftHit" or (label.startswith("pair") and key == "b")
            else "LeftHit")
        marker = {"Right": "R", "Alt": "A", "RightHit": "R", "LeftHit": "L"}[replacement]
        want = "".join(marker if origin == key or isinstance(origin, list) and key in origin
                       else call for origin, call in zip(case["origins"], case["base"]))
        mutated = TMP / f"{label}-{key}"
        materialize(mutated, edit(files, filename, start, word, replacement))
        evidence, _ = probe("official", mutated, case)
        assert evidence["status"] == 0
        got = "".join(target for _, target in calls(tokens(evidence["tsv"])))
        assert got == want, (label, key, got, want)
        comp = compiler(mutated, case, evidence, want)
        verdicts[key] = {"interval": list(region(case, key)[:3]), "replacement": replacement,
                         "expected": want, "pp": got, "c": want if "c" in comp else None,
                         "execution": want if "execution" in comp else None}
    return {
        "gabarito": expected_intervals, "base": case["base"], "B": trace_facts, "C": verdicts,
        "public_status": public["status"], "public_and_compiler_sha256":
            {key: digest(data) for key, data in {**public, **compiled}.items() if key != "status"},
        "copy_only_counterexample": counterexample,
    }


def diagnostics():
    case = {"unit": "bad.prg", "regions": {}}
    directory = TMP / "diagnostic"
    materialize(directory, fixture_files(case))
    base, _ = probe("official", directory, case)
    stdout_diagnostics = [line.decode() for line in base["tsv"].splitlines()
                          if not line.startswith((b"token\t", b"include\t"))]
    assert base["status"] != 0 and b"up03-absent.ch" in base["diagnostics"] + base["tsv"], (
        base["status"], stdout_diagnostics, base["diagnostics"])
    for mode in (*MODES[1:], "archive"):
        observed, _ = probe(mode, directory, case)
        assert observed == base
    return {"status": base["status"], "stdout": stdout_diagnostics,
            "stderr": base["diagnostics"].decode().splitlines()}


def benchmark():
    counts = (0, 128)
    metrics = {count: {mode: [] for mode in MODES} for count in counts}
    sizes = {count: {} for count in counts}
    case = {"unit": "bench.prg", "regions": {}}
    for count in counts:
        files = fixture_files(case)
        unit = files["bench.prg"].replace(b"PROCEDURE Main()\n", b"PROCEDURE Main()\n" +
                                         b"   QOut( PAIR( Tick(), Tick() ) )\n" * count, 1)
        directory = TMP / f"bench-{count}"
        materialize(directory, {**files, "bench.prg": unit})
        baseline, _ = probe("official", directory, case)
        for sample in range(9):
            for mode in (*MODES[sample % len(MODES):], *MODES[:sample % len(MODES)]):
                start = time.perf_counter_ns()
                observed, data = probe(mode, directory, case)
                elapsed = time.perf_counter_ns() - start
                metrics[count][mode].append(elapsed)
                sizes[count][mode] = len(data)
                assert observed == baseline
                if mode != "official":
                    trace = Trace(data, len(tokens(observed["tsv"])), mode)
                    assert len(trace.expansions) == count
    return {mode: {
        "median_ms": [round(statistics.median(metrics[n][mode]) / 1e6, 3) for n in counts],
        "incremental_us_per_expansion": round(
            (statistics.median(metrics[128][mode]) - statistics.median(metrics[0][mode]))
            / 128 / 1000, 2),
        "event_bytes": [sizes[n][mode] for n in counts],
        } for mode in MODES}


def main():
    before = snapshot()
    provenance = tool_metadata()
    provenance["link_ppcore"] = build()
    cases = {name: study(name, case) for name, case in
             json.loads((LAB / "fixtures/gabarito.json").read_text()).items()}
    comparisons = {}
    for left, right in (("pair", "pair-invertido"), ("diretas", "double"),
                        ("serie", "serie-invertida")):
        a, b = (cases[name]["public_and_compiler_sha256"] for name in (left, right))
        comparisons[f"{left} x {right}"] = {key: a[key] == b[key] for key in a}
    assert all(comparisons["pair x pair-invertido"].values()), comparisons
    assert comparisons["diretas x double"]["tsv"] and not comparisons["diretas x double"]["ppt"]
    assert sum(case["B"]["output"]["reuse_observed"] for case in cases.values()) > 0
    assert len(cases["nested"]["B"]["output"]["rewrites"]) == 1
    report = {
        "provenance": provenance,
        "cases": cases, "comparisons": comparisons, "diagnostic_control": diagnostics(),
        "benchmark": {"expansions": [0, 128], "samples": 9, "modes": benchmark()},
    }
    assert snapshot() == before, "Mudança no estado ou no conteúdo dos produtos ignorados"
    report["ignored_files_verified"] = len(before[1])
    assert git("hash-object", CORE) == git("rev-parse", f"{OFFICIAL}:src/pp/ppcore.c")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
