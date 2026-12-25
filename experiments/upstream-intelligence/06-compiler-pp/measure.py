"""Ligação, observação e reprodução do compilador local."""
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

LAB = Path(__file__).resolve().parent
ROOT, AREA = map(Path, sys.argv[1:3])
UP05 = LAB.parent / "05-pp-coverage"
UP03 = LAB.parent / "03-pp-trace"
UPSTREAM = "4b1fbdf964b8520ccd3a03d710512e50df682f53"
REAL = "src/rtl/tgetlist.prg"
BIN = ROOT / "bin/linux/gcc/harbour"
LIB = ROOT / "lib/linux/gcc"
MAIN = ROOT / "src/main/obj/linux/gcc/harbour.o"
FLAGS = ["-std=gnu99", "-O2", "-g0", "-Wall", "-Wextra", "-Werror"]
ARCHIVES = ["hbcplr", "hbpp", "hbnortl", "hbcommon"]
# Harbour lê HARBOUR, INCLUDE e outras opções do ambiente antes da CLI.
# As ferramentas também recebem somente este ambiente controlado.
ENV = {key: os.environ[key] for key in (
    "PATH", "LC_ALL", "TZ", "TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME",
    "PYTHONDONTWRITEBYTECODE", "CCACHE_DISABLE", "GIT_OPTIONAL_LOCKS")}


def prior_module():
    arguments = sys.argv
    sys.argv = [arguments[0], str(ROOT), str(AREA)]
    sys.path.insert(0, str(UP05))
    spec = importlib.util.spec_from_file_location("up05_verify", UP05 / "verify.py")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.argv = arguments
    return module


prior = prior_module()
from collect import collect, compare, projection, sha256
from queries import assess, query_args


def encode(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def digest(path):
    return sha256(path.read_bytes())


def channel(data):
    if data is None:
        return None
    return {"bytes": len(data), "sha256": sha256(data)}


def run(command, cwd, *, check=True, **extra):
    result = subprocess.run(command, cwd=cwd, env={**ENV, **extra},
                            capture_output=True, timeout=120)
    if check and result.returncode:
        raise RuntimeError(f"{command[0]} ({result.returncode}):\n"
                           + (result.stdout + result.stderr).decode(errors="replace"))
    return result


def git(*args):
    return run(["git", *args], ROOT).stdout.decode().strip()


def patch(source, delta, directory):
    # Peças anteriores são aplicadas na ordem usada em 05.
    run(["patch", "--batch", "--forward", "--fuzz=0", source, delta], directory)


def build(directory):
    core = ROOT / "src/pp/ppcore.c"
    flags = [*FLAGS, f"-I{ROOT / 'include'}"]
    libs = [f"-L{LIB}", *[f"-l{name}" for name in ARCHIVES], "-lm", "-lrt"]
    objects = {}
    for mode in ("B", "C"):
        source = directory / "ppcore.c"
        shutil.copyfile(core, source)
        defines = []
        if mode == "C":
            for name in ("copy", "output", "physical"):
                patch(source, UP03 / f"{name}.patch", directory)
            patch(source, LAB.parent / "04-pp-literals/literal.patch", directory)
            patch(source, UP05 / "predefined.patch", directory)
            defines = ["-DUP03_OUTPUT", "-DUP03_PHYSICAL"]
        patch(source, LAB / "observe.patch", directory)
        obj = directory / f"{mode}.o"
        run(["gcc", *flags, *defines, f"-I{LAB}", f"-I{UP03}", "-c", source, "-o", obj], directory)
        objects[mode] = obj

    providers = {}
    reference = directory / "relinked"
    archive_pp = "libhbpp.a(ppcore.o)"
    for mode, output, extra in (("original", reference, []),
                                *((mode, directory / mode, [obj]) for mode, obj in objects.items())):
        link_map = directory / f"{mode}.map"
        command = ["gcc", MAIN, *extra, *libs, f"-Wl,-Map,{link_map}",
                   "-Wl,--trace-symbol=hb_pp_tokenGet,--trace-symbol=hb_compInitPP", "-o", output]
        link = run(command, directory)
        body = link_map.read_text()
        assert "libhbcplr.a(ppcomp.o)" in body and "libhbcplr.a(complex.o)" in body
        assert f"{LIB}/libhbcplr.a(ppcomp.o): definition of hb_compInitPP".encode() in link.stderr
        provider = extra[0].name if extra else archive_pp
        expected = extra[0] if extra else LIB / archive_pp
        assert f"{expected}: definition of hb_pp_tokenGet".encode() in link.stderr
        assert (archive_pp in body) == (not extra)
        assert sum(s.endswith(b"definition of hb_pp_tokenGet") for s in link.stderr.splitlines()) == 1
        symbols = run(["nm", output], directory).stdout
        assert re.search(rb"\bt hb_pp_CompilerSwitch$", symbols, re.M)
        providers[mode] = {"hb_pp_tokenGet": provider, "hb_compInitPP": "libhbcplr.a(ppcomp.o)",
                           "hb_pp_CompilerSwitch": "local a ppcomp.o", "lexer": "libhbcplr.a(complex.o)",
                           "binary": channel(output.read_bytes())}

    old_obj = directory / "probe-core.o"
    run(["gcc", *flags, "-c", core, "-o", old_obj], directory)
    run(["gcc", "-std=c99", *flags[1:], LAB.parent / "02-pp-origin/probe.c", old_obj,
         f"-L{LIB}", "-lhbpp", "-lhbnortl", "-lhbcommon", "-lm", "-lrt",
         "-o", directory / "probe"], directory)
    run(["gcc", "-std=c99", f"-I{ROOT / 'include'}", UP05 / "native-type.c",
         "-o", directory / "native-type"], directory)
    assert int(run([directory / "native-type"], directory).stdout) == 21

    paths = [BIN, MAIN, ROOT / "include/hbverbld.h", core, ROOT / "src/compiler/ppcomp.c"]
    for name in ARCHIVES:
        paths.append(LIB / f"lib{name}.a")
    for archive, relative in (("hbpp", "src/pp"), ("hbcplr", "src/compiler")):
        members = ["ppcore.o", "pptable.o"] if archive == "hbpp" else ["ppcomp.o", "complex.o", "harboury.o"]
        for name in members:
            obj = ROOT / relative / "obj/linux/gcc" / name
            assert run(["ar", "p", LIB / f"lib{archive}.a", name], directory).stdout == obj.read_bytes()
            paths.append(obj)
    return {"inputs_sha256": {p.relative_to(ROOT).as_posix(): digest(p) for p in paths},
            "providers": providers, "relinked_identical": reference.read_bytes() == BIN.read_bytes(),
            "gcc": run(["gcc", "-dumpfullversion"], directory).stdout.decode().strip(),
            "ld": run(["ld", "--version"], directory).stdout.decode().splitlines()[0],
            "python": sys.version.split()[0], "pp_flags": FLAGS,
            "core_blob": git("rev-parse", f"{UPSTREAM}:src/pp/ppcore.c"),
            "upstream": UPSTREAM, "keyword_type": 21}


def parse_events(raw):
    phases = {"initialization": [], "unit": []}
    state = "initialization"
    unit = None
    for line in raw.splitlines():
        event, *fields = line.split(b"\t")
        if event == b"unit":
            assert unit is None, "mais de uma unidade"
            unit = os.fsdecode(bytes.fromhex(fields[0].decode()))
            state = "unit"
        else:
            phases[state].append((event, fields))
    returns, queries, opened = {}, [], []
    for phase, events in phases.items():
        returns[phase] = []
        for event, fields in events:
            if event == b"opened":
                opened.append([phase, os.fsdecode(bytes.fromhex(fields[0].decode()))])
            elif event == b"query":
                file, line, name, error, *value = [part.decode() for part in fields]
                queries.append({"phase": phase, "path": file, "line": int(line),
                                "option": name, "error": int(error),
                                "value": int(value[0]) if value else None})
            elif event == b"return":
                returns[phase].append([int(fields[0]), fields[1].decode()])
            elif event == b"null" and not fields:
                returns[phase].append(None)
            else:
                raise ValueError(f"evento desconhecido {event!r}")
    return {"unit": unit, "returns": returns, "queries": queries, "opened": opened}


def public(cwd, binary, unit, options, outputs, **events):
    outputs.mkdir()
    flags = ["-q0", "-n", f"-p{outputs}/", "-p+", "-gc3", *options, f"-o{outputs}/"]
    result = run([binary, unit, *flags], cwd, check=False, **events)
    data = {"stdout": result.stdout, "stderr": result.stderr}
    for suffix in ("ppo", "ppt", "c"):
        path = outputs / Path(unit).with_suffix("." + suffix).name
        data[suffix] = path.read_bytes() if path.is_file() else None
    for suffix, content in data.items():
        if content is not None:
            (outputs / ("captured." + suffix)).write_bytes(content)
    return result.returncode, data


def probe(directory, cwd, unit):
    ppo, ppt = directory / "probe.ppo", directory / "probe.ppt"
    result = run([directory.parent / "probe", "include", "-", unit, ppo, ppt], cwd, check=False)
    data = {"tsv": result.stdout, "diagnostics": result.stderr,
            "ppo": ppo.read_bytes(), "ppt": ppt.read_bytes()}
    messages = [line.decode(errors="replace") for line in result.stdout.splitlines()
                if not line.startswith((b"token\t", b"include\t"))]
    files = [os.fsdecode(bytes.fromhex(line.split(b"\t")[1].decode()))
             for line in result.stdout.splitlines() if line.startswith(b"include\t")]
    files = {path: digest(cwd / path) for path in [unit, *files]}
    return {"status": result.returncode, "diagnostics": messages, "files": files,
            "channels": {name: channel(value) for name, value in data.items()}}, data


def rows_from(capture):
    return [(seq, kind, bytes.fromhex(word)) for seq, (kind, word) in enumerate(
        (entry for entry in capture["returns"]["unit"] if entry is not None), 1)]


def make_case(directory, label, unit, cwd, flags, build_info):
    directory.mkdir()
    outputs = directory / "output"
    runs, paths, trace, captured = {}, {}, b"", {}
    for mode, binary in (("A", BIN), ("B", directory.parent / "B"), ("C", directory.parent / "C")):
        paths[mode] = directory / f"{mode}.returns"
        origin = directory / "origins"
        runs[mode] = public(cwd, binary, unit, flags, outputs,
                            UP06_EVENTS=str(paths[mode]), UP03_EVENTS=str(origin))
        outputs.rename(directory / mode)
        if mode != "A":
            raw = paths[mode].read_bytes() if paths[mode].exists() else b""
            captured[mode] = parse_events(raw)
        if mode == "C" and origin.exists():
            trace = origin.read_bytes()

    baseline_status, baseline = runs["A"]
    equality = {mode: {"status": status == baseline_status,
                       **{name: value is not None and value == baseline[name] for name, value in data.items()}}
                for mode, (status, data) in runs.items() if mode != "A"}
    streams = {mode: {phase: channel(encode(rows)) | {"calls": len(rows), "null": rows.count(None)}
                      for phase, rows in capture["returns"].items()} for mode, capture in captured.items()}
    same_capture = captured["B"] == captured["C"]
    rows = rows_from(captured["C"])
    native = projection(rows_from(captured["B"]))
    include_lines = [b"include\t" + os.fsencode(path).hex().encode()
                     for phase, path in captured["C"]["opened"] if phase == "unit" and path != unit]
    context = {"unit": unit, "profile": label,
               "working_directory": "checkout" if cwd == ROOT else "controle temporário",
               "options": ["-q0", "-n", "-p<output>/", "-p+", "-gc3", *flags, "-o<output>/"],
               "rules": "embutidas", "command_line_defines": [], "dynamic_defines": True,
               "queries": captured["C"]["queries"], "upstream": UPSTREAM,
               "build": build_info["inputs_sha256"]["bin/linux/gcc/harbour"],
               "instrumented_builds": {mode: build_info["providers"][mode]["binary"]["sha256"]
                                       for mode in ("B", "C")}}
    processed_status = next((status for status, _ in runs.values() if status), 0)
    case = {**context, "status": processed_status, "records": [], "reasons": {}}
    trace_error = None
    try:
        # As arestas podem incluir raízes instaladas antes da unidade.
        # Os números de saída devem corresponder somente aos retornos do PRG.
        assert captured["C"]["unit"] == unit
        assert not any(entry is not None for entry in captured["C"]["returns"]["initialization"])
        case.update(collect(context, {"status": processed_status, "tsv": b"\n".join(include_lines)},
                            trace, lambda _: rows, prior.ProcessTrace, cwd, cwd, memory=False))
        assert set(case["files"]) == {path for phase, path in captured["C"]["opened"] if phase == "unit"}
        if unit == REAL:
            for path, meta in case["files"].items():
                blob = run(["git", "cat-file", "blob", f"{UPSTREAM}:{path}"], ROOT).stdout
                assert sha256(blob) == meta["sha256"], path
        roots = prior.ProcessTrace(trace, len(rows)).process_roots
        case["predefined_roots"] = roots
    except (AssertionError, ValueError, KeyError, UnicodeError) as error:
        if not processed_status:
            trace_error = f"{type(error).__name__}: {error}"
    coverage = compare(case["records"], native)
    case["configuration_id"] = sha256(encode([context, case.get("revision")]))
    warning_site = ("include/hbclass.ch", 118) if unit == REAL else (unit, 1)
    observed = [row["value"] for row in context["queries"]
                if (row["path"], row["line"]) == warning_site and row["option"] == "w"]
    expected = {"original": 0, "w2": 2, "w3": 3, "threshold-w2": 2, "threshold-w3": 3}
    unit_returns = captured["C"]["returns"]["unit"]
    case["equivalence"] = (processed_status == 0 and unit_returns[-1:] == [None]
                           and same_capture and all(all(values.values()) for values in equality.values())
                           and coverage["same_sequence"] and not trace_error
                           and (label not in expected or observed == [expected[label]]))
    metrics = {**{key: case[key] for key in (*context, "configuration_id", "equivalence")},
               "runs": {mode: {"status": status, "channels": {name: channel(value) for name, value in data.items()},
                               "stderr": data["stderr"].decode(errors="replace")}
                        for mode, (status, data) in runs.items()},
               "against_A": equality, "same_BC_events": same_capture, "returns": streams,
               "captured_bytes": {mode: p.stat().st_size if p.exists() else 0 for mode, p in paths.items()},
               "coverage": coverage, "origin_exact": sum(row["origin"] is not None for row in case["records"]),
               "unknown": case["reasons"], "predefined_roots": case.get("predefined_roots"),
               "trace": channel(trace), "trace_error": trace_error,
               "index_records_bytes": len(encode(case["records"])), "files": case.get("files"),
               "revision": case.get("revision"), "warning_level_at_site": observed}
    return case, native, metrics, baseline


def query_tests(index):
    samples = {}
    for label in ("original", "w2", "w3"):
        case = index["cases"][label]
        if case["status"] or not case["equivalence"]:
            samples[label] = assess(index, label, "direct", 1)
            continue
        selected = {}
        for key, path in (("prg", REAL), ("ch", "include/hbclass.ch")):
            candidates = [row for row in case["records"] if row["origin"] and row["origin"]["path"] == path]
            if key == "ch":
                candidates = [row for row in candidates if any(edge["kind"] == "literal"
                                                               for edge in row["identity"]["edges"])]
            else:
                candidates = [row for row in candidates if row["value"] == "HBGetList"]
            if not candidates:
                selected[key] = {"status": "insuficiente", "reason": "origem_de_exemplo_indisponivel"}
                continue
            row = candidates[0]
            origin = row["origin"]
            response = assess(index, label, "direct", row["seq"])
            assert response["status"] == "vinculos" and response["origin"] == origin
            inverse_args = [origin["path"], origin["sha256"], *origin["range"]]
            back = assess(index, label, "inverse", *inverse_args)
            assert back["status"] == "vinculos" and row["seq"] in back["sequences"]
            selected[key] = {"direct": response, "inverse": back}
        samples[label] = selected

    real = index["cases"]["original"]
    tests = {
        "absent": assess(index, "ausente", "direct", 1),
        "failed": assess(index, "missing-include", "direct", 1),
    }
    assert tests["absent"]["reason"] == "unidade_ou_perfil_ausente"
    assert tests["failed"]["reason"] == "falha_de_processamento"
    if real["equivalence"]:
        row = next(row for row in real["records"] if row["origin"])
        origin = row["origin"]
        tests["wrong_revision"] = assess(index, "original", "inverse", origin["path"], "0" * 64, *origin["range"])
        assert tests["wrong_revision"]["reason"] == "revisao_errada"
        unknown = [row for row in real["records"] if not row["origin"]]
        for reason in real["reasons"]:
            row = next(row for row in unknown if row["reason"] == reason)
            tests[reason] = assess(index, "original", "direct", row["seq"])
            assert tests[reason]["status"] == "insuficiente"
        for test, damaged in (
            ("omission", {**real, "records": real["records"][1:]}),
            ("missing_parity", {**real, "equivalence": False}),
        ):
            altered = {**index, "cases": {**index["cases"], "original": damaged}}
            tests[test] = assess(altered, "original", "direct", row["seq"])
            assert tests[test]["reason"] == "paridade_insuficiente"

    published = json.loads((UP05 / "results/index.json").read_bytes())
    cases = prior.checked(published)
    source_sha = cases["survivor"]["files"]["survivor.prg"]["sha256"]
    for start, sequence in ((66, 17), (91, 30)):
        response = prior.inverse(cases, "survivor.prg", source_sha, start, start + 4, label="survivor")
        assert response["configurations"]["survivor"]["sequences"] == [sequence]
        assert prior.direct(cases, "survivor", sequence)["value"] == "QOut"
        tests[f"QOut-{sequence}"] = response["configurations"]["survivor"]
    return {"examples": samples, "negative_and_regression": tests}


def experiment(directory):
    directory.mkdir()
    build_info = build(directory)
    help_result = run([BIN], directory, check=False)
    build_info["warnings_help"] = [line.decode().strip() for line in help_result.stdout.splitlines()
                                   if re.match(rb"\s*-w", line, re.I)]
    assert any("-w[<level>]" in line or "-w<level>" in line for line in build_info["warnings_help"])
    build_info["version"] = run([BIN, "-build"], directory).stdout.decode().splitlines()[0]
    build_info["original_main"] = MAIN.relative_to(ROOT).as_posix()

    # A mesma unidade e o mesmo caminho de saída são usados em cada tríade.
    controls = directory / "controls"
    controls.mkdir()
    threshold = (b"#if __pragma( WARNINGLEVEL ) < 3\n"
                 b"FUNCTION Threshold()\n   RETURN \"abaixo\"\n"
                 b"#else\nFUNCTION Threshold()\n   RETURN \"limiar\"\n#endif\n")
    (controls / "threshold.prg").write_bytes(threshold)
    failed = b'#include "up06-missing-include.ch"\nFUNCTION Missing()\n   RETURN NIL\n'
    (controls / "failed.prg").write_bytes(failed)
    cases, native, metrics, baselines = {}, {}, {}, {}

    profiles = [
        ("original", REAL, ROOT, ["-iinclude"]),
        ("w2", REAL, ROOT, ["-iinclude", "-w2"]),
        ("w3", REAL, ROOT, ["-iinclude", "-w3"]),
        ("threshold-w2", "threshold.prg", controls, ["-w2"]),
        ("threshold-w3", "threshold.prg", controls, ["-w3"]),
        ("missing-include", "failed.prg", controls, []),
    ]
    for label, unit, cwd, options in profiles:
        cases[label], native[label], metrics[label], baselines[label] = make_case(
            directory / label, label, unit, cwd, options, build_info)

    contrast = {}
    for label, cwd, unit, baseline in (("original", ROOT, REAL, baselines["original"]),
                                       ("threshold", controls, "threshold.prg", baselines["threshold-w2"])):
        probe_dir = directory / f"probe-{label}"
        probe_dir.mkdir()
        report, data = probe(probe_dir, cwd, unit)
        contrast[label] = {**report, "same_as_A": {name: data[name] == baseline[name] for name in ("ppo", "ppt")}}
    previous = json.loads((UP05 / "results/observations.json").read_bytes())["core"]
    contrast["up05"] = {
        "same_probe_status": contrast["original"]["status"] == previous["status"],
        "same_probe_diagnostics": contrast["original"]["diagnostics"] == previous["diagnostics"],
        "same_probe_channels": {key: info["sha256"] == previous["public_sha256"][key]
                                for key, info in contrast["original"]["channels"].items()},
        "same_official_channels": {
            key: baselines["original"][key] is not None
            and sha256(baselines["original"][key]) == previous["compiler"][key + "_sha256"]
            for key in ("ppo", "ppt")
        },
    }
    control = {}
    for label in ("threshold-w2", "threshold-w3"):
        ppo = baselines[label]["ppo"] or b""
        control[label] = [value for value in ("abaixo", "limiar") if ('"' + value + '"').encode() in ppo]
    contrast["threshold_branches"] = control
    contrast["threshold_isolated"] = control == {"threshold-w2": ["abaixo"], "threshold-w3": ["limiar"]}
    contrast["real_raw_variation"] = {
        name: baselines["w2"][name] != baselines["w3"][name] for name in baselines["w2"]
    }
    contrast["real_w2_w3_first_difference"] = {}
    for name in ("ppo", "ppt"):
        left, right = (baselines[label][name] for label in ("w2", "w3"))
        if left is not None and right is not None and left != right:
            offset = next((i for i, (a, b) in enumerate(zip(left, right)) if a != b),
                          min(len(left), len(right)))
            contrast["real_w2_w3_first_difference"][name] = offset
    contrast["legacy_bytes_match_w3"] = {
        name: contrast["original"]["channels"][name] == channel(baselines["w3"][name])
        for name in ("ppo", "ppt")
    }
    index = {"cases": cases, "native": native}
    return {"build": build_info, "profiles": metrics, "contrast": contrast, "queries": query_tests(index)}, index


def main(args):
    assert git("diff", "--name-only", UPSTREAM, "--", "src", "include", "config") == ""
    assert git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config") == ""
    before = prior.prior.snapshot()
    try:
        if args and args[0] == "query":
            request = query_args(args[1:])
            _, index = experiment(AREA / "query")
            index_file = AREA / "index.json"
            index_file.write_bytes(encode(index))
            answer = assess(json.loads(index_file.read_bytes()), *request)
            print(json.dumps(answer, ensure_ascii=False, indent=2))
            return 0 if answer["status"] in ("vinculos", "zero_observado") else 2
        if args not in ([], ["--record"]):
            raise SystemExit("uso: reproduce.sh [--record | query direct ... | query inverse ...]")
        first, index = experiment(AREA / "one")
        second, second_index = experiment(AREA / "two")
        first_raw = encode([first, index])
        second_raw = encode([second, second_index])
        repeat = {"runs": 2, "identical": first_raw == second_raw,
                  "sha256": [sha256(first_raw), sha256(second_raw)],
                  "index": channel(encode(index)),
                  "materialized_bytes": len(first_raw),
                  "ignored_files_checked": len(before[1])}
        outputs = {"observations.json": first, "repeat.json": repeat}
    finally:
        assert prior.prior.snapshot() == before, "mudança no checkout, índice ou produtos ignorados"
    for name, data in outputs.items():
        target = LAB / "results" / name
        content = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
        if args == ["--record"]:
            target.write_bytes(content)
        else:
            assert target.read_bytes() == content, f"resultado publicado diverge em {name}"
    assert repeat["identical"], "As duas reproduções divergem"
    print("Duas reproduções idênticas. Inventário conferido.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[3:]))
