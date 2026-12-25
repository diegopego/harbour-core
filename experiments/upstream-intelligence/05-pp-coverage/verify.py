"""Reprodução e avaliação independente do índice."""
import argparse
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import sys

LAB = Path(__file__).resolve().parent
ROOT, TMP = map(Path, sys.argv[1:3])
UP04 = LAB.parent / "04-pp-literals"
arguments = sys.argv
sys.argv = arguments[:3]
sys.path.insert(0, str(UP04))
spec = importlib.util.spec_from_file_location("up04_verify", UP04 / "verify.py")
prior = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(prior)
finally:
    sys.path.pop(0)
    sys.argv = arguments
old = prior.old

from collect import KEYWORD, collect, compare, projection, sha256
from coverage_query import checked, direct, inverse

FIXTURES = LAB / "fixtures"
REAL = "src/rtl/tgetlist.prg"


def initial():
    case = {"unit": "survivor.prg", "regions": {}}
    directory = TMP / "initial"
    files = old.fixture_files(case)
    old.materialize(directory, files)
    data = files[case["unit"]]
    sha = old.digest(data)
    assert sha == "4520bfabc7e8025e2955bb3fa3cda03ea6f3a74c955464a0bfd547fa756f6f16"
    assert data[66:70] == b"QOut"
    published = prior.read_json(UP04 / "results/observations.json")
    before = prior.inverse(prior.configurations(published), case["unit"], sha, 66, 70)
    assert [row["value"] for row in published["matrix"]["survivor"]["modes"]["literal"]
            ["occurrences"]] == ["Tick", "Tick"]
    assert before["covered"]["survivor"]["count"] == 0
    public, _ = old.probe("official", directory, case)
    assert prior.channel_hashes(public) == published["matrix"]["survivor"]["public_sha256"]
    qouts = [seq for seq, kind, word in old.tokens(public["tsv"]) if kind == 21 and word == b"QOut"]
    assert len(qouts) == 2
    return {"old_inverse": before, "bytes": "QOut", "native_sequences": qouts}


def build_real():
    source = TMP / "ppcore.c"  # Already prepared by Upstream 04's build.
    old.run(["patch", "--batch", "--fuzz=0", source, LAB / "predefined.patch"])
    flags = ["-O2", "-g0", "-Wall", "-Wextra", "-Werror", f"-I{old.INCLUDE}"]
    obj = TMP / "real.o"
    old.run(["gcc", "-std=gnu99", *flags, "-DUP03_OUTPUT", "-DUP03_PHYSICAL",
             f"-I{prior.PREVIOUS}", "-c", source, "-o", obj])
    link_map = TMP / "real.map"
    result = old.run(["gcc", "-std=c99", *flags, old.OLD / "probe.c", obj, f"-L{old.LIB}",
                      "-lhbpp", "-lhbnortl", "-lhbcommon", "-lm", "-lrt",
                      f"-Wl,-Map,{link_map},--trace-symbol=hb_pp_tokenGet",
                      "-o", TMP / "real"], tag="link-real")
    assert f"{obj}: definition of hb_pp_tokenGet".encode() in result.stderr
    assert "libhbpp.a(ppcore.o)" not in link_map.read_text()


class ProcessTrace(prior.Trace):
    """Bound explicit predefined roots by process lifetime, preserving edge checks."""

    def __init__(self, events, count):
        predefined, ended = set(), set()
        rows = []
        for line in events.splitlines(keepends=True):
            event, *fields = line.split()
            if event == b"predefined":
                predefined.add(int(fields[0]))
            else:
                rows.append(line)
                if event in (b"free", b"rewrite"):
                    ended.add(int(fields[0]))
        self.process_roots = sorted(predefined - ended)
        # The old validator models teardown by retiring every remaining ID.
        # Predefined roots remain valid through the end of this process.
        rows.extend(f"free\t{token}\n".encode() for token in self.process_roots)
        super().__init__(b"".join(rows), count)
        assert set(self.process_roots) <= {edge["from"] for edge in self.parents.values()
                                          if edge["kind"] == "literal"}
        assert not set(self.process_roots) & self.physical.keys()


def real_probe(mode, directory):
    prefix = directory / mode
    events = prefix.with_suffix(".events")
    events.write_bytes(b"")
    result = old.run([TMP / mode, "include", "-", REAL, prefix.with_suffix(".ppo"),
                      prefix.with_suffix(".ppt")], ROOT, check=False,
                     env={**os.environ, "UP03_EVENTS": str(events)})
    prefix.with_suffix(".stdout").write_bytes(result.stdout)
    prefix.with_suffix(".stderr").write_bytes(result.stderr)
    public = {key: prefix.with_suffix("." + key).read_bytes() for key in ("ppo", "ppt")}
    public.update(tsv=result.stdout, diagnostics=result.stderr, status=result.returncode)
    return public, events.read_bytes()


def observe(label, case, directory, *, memory=False, real=False):
    boundary = ROOT if real else directory
    unit = "<buffer>" if memory else case["unit"]
    context = {"unit": unit, "profile": case.get("defines", [])}
    if memory:
        context["buffer_sha256"] = sha256(case["unit"].encode())
    suffix = "-memory" if memory else ""
    if real:
        public, _ = real_probe("official", directory)
        unpatched, unpatched_events = real_probe("literal", directory)
        assert unpatched == public
        try:
            prior.Trace(unpatched_events, len(old.tokens(public["tsv"])))
        except AssertionError:
            unpatched_trace_rejected = True
        else:
            unpatched_trace_rejected = False
        observed, events = real_probe("real", directory)
    else:
        public, _ = old.probe("official" + suffix, directory, case)
        observed, events = old.probe("literal" + suffix, directory, case)
    assert observed == public, (label, [key for key in public if public[key] != observed[key]])
    trace_type = ProcessTrace if real else prior.Trace
    record = collect(context, observed, events, old.tokens, trace_type,
                     boundary, boundary, memory=memory)
    native = projection(old.tokens(public["tsv"]))
    parity = compare(record["records"], native)
    assert parity["same_sequence"] and not parity["duplicate_sequences"], (label, parity)
    if real:
        record["predefined_roots"] = ProcessTrace(events, record["public_token_count"]).process_roots
        assert unpatched_trace_rejected == bool(record["predefined_roots"])
        compiler = old.run([old.BIN / "harbour", REAL, "-q0", "-n",
                            f"-p{directory}/", "-p+", "-gc3", "-iinclude", f"-o{directory}/"],
                           ROOT, check=False)
        (directory / "harbour.stdout").write_bytes(compiler.stdout)
        (directory / "harbour.stderr").write_bytes(compiler.stderr)
        record["compiler"] = {"status": compiler.returncode}
        if not compiler.returncode:
            for channel in ("ppo", "ppt"):
                data = (directory / Path(REAL).with_suffix("." + channel).name).read_bytes()
                record["compiler"][channel + "_matches"] = data == public[channel]
                record["compiler"][channel + "_sha256"] = sha256(data)
        record["unpatched_trace_rejected"] = unpatched_trace_rejected
    record["public_sha256"] = prior.channel_hashes(public)
    if public["status"]:
        record["diagnostics"] = [line.decode(errors="replace") for line in
                                 (public["tsv"] + public["diagnostics"]).splitlines()
                                 if not line.startswith((b"token\t", b"include\t"))]
    summary = {**parity, "exact_bytes": sum(r["origin"] is not None for r in record["records"]),
               "unknown": sum(record["reasons"].values()), "reasons": record["reasons"],
               "event_bytes": record["event_bytes"], "public_tsv_bytes": len(public["tsv"]),
               "index_records_bytes": len(json.dumps(record["records"], ensure_ascii=False,
                                                     separators=(",", ":")).encode()),
               "status": public["status"], "channels_equal": list(public)}
    return record, native, summary


def gather():
    matrix = prior.read_json(FIXTURES / "matrix.json")
    cases, native, metrics, inputs = {}, {}, {}, {}
    extras = {"twice": {"unit": "twice.prg"}, "chain": {"unit": "chain.prg"},
              "blind": {"unit": "blind.prg"}, "diagnostic": {"unit": "bad.prg"},
              "memory": {"unit": prior.MEMORY}}
    for label, case in {**matrix, **extras}.items():
        files = {} if label == "memory" else old.fixture_files({**case, "regions": {}})
        if label == "twice":
            files.update({path.name: path.read_bytes() for path in (UP04 / "fixtures").iterdir()})
        elif label == "chain":
            files.update({path.name: path.read_bytes() for path in FIXTURES.glob("chain.*")})
        elif label == "blind":
            files["blind.prg"] = (FIXTURES / "blind.prg").read_bytes()
        directory = TMP / ("case-" + label)
        old.materialize(directory, files)
        inputs[label] = files
        cases[label], native[label], metrics[label] = observe(label, case, directory,
                                                              memory=label == "memory")
        assert cases[label]["status"] == int(label == "diagnostic"), label
    directory = TMP / "case-core"
    directory.mkdir()
    cases["core"], native["core"], metrics["core"] = observe("core", {"unit": REAL}, directory,
                                                            real=True)
    return {"cases": cases, "native": native}, metrics, inputs


def regression(cases, *, full):
    published = prior.read_json(UP04 / "results/observations.json")
    scores = Counter()
    for label, saved in published["matrix"].items():
        current = {r["seq"]: r for r in cases[label]["records"]}
        reference = saved["modes"]["literal"]["occurrences"]
        measured = [current[row["seq"]] for row in reference]
        assert [(r["seq"], r["value"], r["origin"], r["reason"]) for r in measured] == [
            (r["seq"], r["value"], r["origin"], r["reason"]) for r in reference], label
        assert cases[label]["public_sha256"] == saved["public_sha256"], label
        scores.update("correct" if r["origin"] else "unknown" for r in measured)
    assert scores == {"correct": 31, "unknown": 3}
    for label in ("twice", "memory", "diagnostic"):
        assert cases[label]["public_sha256"] == published[label]["public_sha256"], label
    evidence = {"configurations": len(published["matrix"]), "targets": sum(scores.values()),
                "correct": scores["correct"], "unknown": scores["unknown"], "wrong": 0, "extra": 0}
    if full:
        directory = TMP / "regression04"
        directory.mkdir()
        result = old.run([sys.executable, UP04 / "verify.py", ROOT, directory], directory,
                         env={**os.environ, "TMPDIR": str(directory), "TMP": str(directory),
                              "TEMP": str(directory)}, tag="up04")
        measured = json.loads(result.stdout)
        for name in ("matrix_score", "negative_survivor", "regression", "shared_edits",
                     "inverse", "regression_count"):
            assert measured[name] == published[name], name
        assert measured["twice"]["mutations"] == published["twice"]["mutations"]
        evidence.update(mutations=measured["regression_count"],
                        twice_mutations=len(measured["twice"]["mutations"]),
                        mutation_sha256=sha256(json.dumps(
                            [measured["regression"], measured["shared_edits"],
                             measured["twice"]["mutations"]], sort_keys=True).encode()))
    return evidence


def compiled(directory, case, public):
    unit = case["unit"]
    flags = [f"-i{old.INCLUDE}", *(f"-d{define}" for define in case.get("defines", ()))]
    result = old.run([old.BIN / "harbour", unit, "-q0", "-n", "-p", "-p+", "-gc3", *flags],
                     directory, tag="harbour")
    files = {key: (directory / Path(unit).with_suffix("." + key)).read_bytes()
             for key in ("ppo", "ppt", "c")}
    assert all(files[key] == public[key] for key in ("ppo", "ppt")), directory.name
    return {"status": result.returncode, **{key + "_sha256": sha256(value)
                                            for key, value in files.items()}}


def mutate(name, files, path, start, word, replacement, unit, *, execution=None):
    directory = TMP / ("new-edit-" + name)
    old.materialize(directory, old.edit(files, path, start, word, replacement))
    return compile_fixture(directory, unit, execution)


def compile_fixture(directory, unit, execution=None):
    case = {"unit": unit}
    public, _ = old.probe("official", directory, case)
    assert public["status"] == 0
    evidence = compiled(directory, case, public)
    if execution is not None:
        work = directory / "work"
        work.mkdir()
        old.run([old.BIN / "hbmk2", "-quiet", "-gtstd", unit, "-oobserve", f"-workdir={work}"],
                directory, tag="hbmk2")
        output = old.run([directory / "observe"], directory, tag="execution").stdout
        assert output.split()[-1].decode() == execution
        evidence["execution"] = execution
    return projection(old.tokens(public["tsv"])), evidence


def tests(data, inputs, before):
    cases = checked(data)
    output = {}

    def ask(name, label, path, interval, expected, sequences=(), *, sha=None):
        case = cases[label]
        file = case["files"].get(path, {})
        sha = sha or file.get("sha256", "0" * 64)
        response = inverse(cases, path, sha, *interval, label=label)["configurations"][label]
        assert response["status"] == expected and response["sequences"] == list(sequences), (name, response)
        output[name] = response

    for i, (interval, seq) in enumerate(zip(([66, 70], [91, 95]), before["native_sequences"]), 1):
        ask(f"qout-{i}", "survivor", "survivor.prg", interval, "vinculos", [seq])
        native, evidence = mutate(f"qout-{i}", inputs["survivor"], "survivor.prg", interval[0],
                                  "QOut", "OutStd", "survivor.prg")
        expected = [[s, k, b"OutStd".hex() if s == seq else w] for s, k, w in data["native"]["survivor"]]
        assert native == expected
        output[f"qout-{i}"]["mutation"] = {**evidence, "changed_native_sequences": [seq]}
    ask("tick-prg", "survivor", "survivor.prg", [77, 81], "vinculos", [20])
    ask("tick-ch", "survivor", "survivor.ch", [75, 79], "vinculos", [24])

    for label in prior.PROFILE_LABELS:
        case = cases[label]
        repeat = bool(case["profile"])
        # These inactive intervals were edited independently by Upstream 04.
        case["tested_ranges"] = {"profile.ch": [[73, 80], [138, 146]]}
        for name, interval, active in (("left", [73, 80], repeat), ("right", [138, 146], not repeat)):
            ask(f"{label}-{name}", label, "profile.ch", interval,
                "vinculos" if active else "zero_observado", [32 if repeat else 26] if active else [])
    ask("repeat-argument", "unit-a-repeat", "unit_a.prg", [77, 81], "vinculos", [21, 27])
    ask("twice-ch", "twice", "twice.ch", [39, 43], "vinculos", [24, 34])
    ask("twice-first", "twice", "twice.prg", [75, 79], "vinculos", [20])
    ask("twice-second", "twice", "twice.prg", [91, 95], "vinculos", [30])
    ask("wrong-path", "survivor", "wrong/survivor.prg", [66, 70], "insuficiente")
    ask("old-hash", "survivor", "survivor.prg", [66, 70], "insuficiente", sha="0" * 64)
    ask("partial", "survivor", "survivor.prg", [67, 70], "insuficiente")
    ask("outside", "survivor", "survivor.prg", [600, 601], "insuficiente")
    ask("unmeasured-in-file", "survivor", "survivor.prg", [0, 1], "insuficiente")
    ask("nested-fragment", "nested", "nested.prg", [77, 81], "zero_observado")
    assert output["nested-fragment"]["may_miss_links"]
    ask("cr-interno", "cr-interno", "layout.prg", [86, 91], "insuficiente")
    ask("buffer", "memory", "survivor.prg", [66, 70], "insuficiente")
    ask("include-failure", "diagnostic", "bad.prg", [0, 1], "insuficiente")
    for name, label, seq in (("nested-output", "nested", 19), ("cr-output", "cr-interno", 22),
                             ("no-sequence", "survivor", 1000), ("missing-config", "missing", 1),
                             ("non-keyword", "survivor", 1)):
        output[name] = direct(cases, label, seq)
        assert output[name]["status"] == "insuficiente", (name, output[name])

    chain_files = inputs["chain"]
    chain = cases["chain"]["records"]
    for name, path, start, want, edges in (("literal-copy", "chain.ch", 30, "LT", ["literal", "copy"]),
                                          ("same-text-control", "chain.prg", 80, "TL", [])):
        key = {"path": path, "sha256": sha256(chain_files[path]), "range": [start, start + 4]}
        row, = [row for row in chain if row["origin"] == key]
        assert [edge["kind"] for edge in row["identity"]["edges"]] == edges
        native, evidence = mutate(name, chain_files, path, start, "Tick", "LeftHit",
                                  "chain.prg", execution=want)
        expected = [[s, k, b"LeftHit".hex() if s == row["seq"] else w] for s, k, w in data["native"]["chain"]]
        assert native == expected
        output[name] = {"occurrence": row, "mutation": evidence}
    _, output["chain-base"] = compile_fixture(TMP / "case-chain", "chain.prg", "TT")

    blind = [row for row in cases["blind"]["records"] if row["value"] == "NeblinaDeCaju57"]
    assert len(blind) == 2 and all(row["origin"] for row in blind)
    assert sha256((LAB / "collect.py").read_bytes()) == "91da940adc8d551dcb3d9b73ce06c8cfa180d21d4923c9e63361da223cbfb18b"
    output["blind"] = blind

    damaged_file = TMP / "omitted.json"
    snapshot = json.loads(json.dumps(data))
    records = snapshot["cases"]["survivor"]["records"]
    records[:] = [r for r in records if r["seq"] != before["native_sequences"][0]]
    damaged_file.write_text(json.dumps(snapshot))
    damaged = prior.read_json(damaged_file)
    cli = old.run([sys.executable, LAB / "coverage_query.py", damaged_file, "inverse",
                   "survivor.prg", cases["survivor"]["files"]["survivor.prg"]["sha256"],
                   "66", "70", "--case", "survivor"], check=False)
    assert cli.returncode == 2 and json.loads(cli.stdout)["status"] == "insuficiente"
    output["omission"] = compare(damaged["cases"]["survivor"]["records"], data["native"]["survivor"])
    assert output["omission"]["missing"] == 1
    try:
        checked(damaged)
    except ValueError as error:
        output["omission"]["query_rejected"] = str(error)
        output["omission"]["cli_exit_status"] = cli.returncode
    else:
        raise AssertionError("a consulta aceitou um índice incompleto")
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="pular as 44 mutações de regressão")
    args = parser.parse_args(arguments[3:])
    before = prior.snapshot()
    try:
        metadata = old.tool_metadata()
        metadata.pop("gdb_info_line")
        metadata["link_ppcore"] = prior.build(("official", "physical", "literal"))
        old.run(["gcc", "-std=c99", f"-I{old.INCLUDE}", LAB / "native-type.c",
                 "-o", TMP / "native-type"])
        assert int(old.run([TMP / "native-type"]).stdout) == KEYWORD
        build_real()
        metadata["link_ppcore"]["real"] = "real.o"
        metadata["python"] = sys.version.split()[0]
        metadata["prior_manifest_sha256"] = {
            name: sha256((folder / name).read_bytes())
            for folder, name in [(UP04, "literal.patch"), (UP04, "verify.py"),
                                 (UP04, "query.py"), (prior.PREVIOUS, "copy.patch"),
                                 (prior.PREVIOUS, "output.patch"), (prior.PREVIOUS, "physical.patch"),
                                 (prior.PREVIOUS, "trace.inc"), (old.OLD, "probe.c")]
        }
        metadata["predefined_patch_sha256"] = sha256((LAB / "predefined.patch").read_bytes())
        first = initial()
        assert first == prior.read_json(LAB / "results/initial.json")
        data, metrics, inputs = gather()
        regression_evidence = regression(data["cases"], full=not args.quick)
        queries = tests(data, inputs, first)
        report = {"metadata": metadata, "metrics": metrics, "regression": regression_evidence,
                  "queries": queries, "ignored_files_verified": len(before[1])}
    finally:
        assert prior.snapshot() == before, "mudança no checkout, índice ou ignorados"
    print(json.dumps({"report": report, "index": data}, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
