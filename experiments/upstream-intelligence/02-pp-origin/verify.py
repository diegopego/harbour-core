"""Orquestra as ferramentas nativas e verifica o gabarito em cópias privadas."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
OLD = LAB.parent / "01-tools" / "fixtures"
CONTROL = Path(sys.argv[1]).resolve()
SOURCE = CONTROL / "source"
BIN = SOURCE / "bin/linux/gcc"
INCLUDE = SOURCE / "include"
RUNS = CONTROL / "pp-origin-runs"
RUNS.mkdir()
RESULTS = RUNS / "results"
RESULTS.mkdir()
(RESULTS / "tokens").mkdir()
ENV = {
    "HOME": str(CONTROL / "home"),
    "PATH": f"{BIN}:/usr/bin:/bin",
    "LC_ALL": "C",
    "TERM": "dumb",
    "TMPDIR": str(RUNS),
}

FIXTURES = {
    path.name: path.read_bytes()
    for path in (LAB / "fixtures").iterdir()
    if path.suffix in (".prg", ".ch")
}
INTERVALS = json.loads((LAB / "fixtures/intervals.json").read_text())
TARGETS = {
    "TICK": "T", "LEFTHIT": "L", "RIGHTHIT": "R", "LEFTALT": "A",
    "DBSEEK": "DBSEEK", "NUMBER": "NUMBER", "REMOVED": "REMOVED",
}


def run(command, directory, log=None):
    process = subprocess.run(command, cwd=directory, env=ENV, capture_output=True, timeout=90)
    if log:
        (directory / log).write_bytes(process.stdout + process.stderr)
    process.check_returncode()
    return process.stdout


def write_json(name, data):
    (RESULTS / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def locations():
    records = {}
    for label, (name, start, end, spelling) in INTERVALS.items():
        source = FIXTURES[name]
        assert source[start:end] == spelling.encode(), label
        prefix = source[:start]
        line_start = prefix.rfind(b"\n") + 1
        column = prefix[line_start:]
        records[label] = {
            "file": name,
            "line": prefix.count(b"\n") + 1,
            "byte_range": [start, end],
            "byte_columns": [len(column), len(column) + end - start],
            "character_columns": [len(column.decode()), len(column.decode()) + len(spelling)],
            "text": spelling,
        }
    return records


def apply_edits(fixtures, edits):
    patches = {}
    for label, replacement in edits:
        name, start, end, spelling = INTERVALS[label]
        patches.setdefault(name, []).append((start, end, spelling, replacement))
    for name, changes in patches.items():
        data = fixtures[name]
        for start, end, spelling, replacement in sorted(changes, reverse=True):
            assert data[start:end] == spelling.encode()
            data = data[:start] + replacement.encode() + data[end:]
        fixtures[name] = data


def token_rows(raw):
    for line in raw.decode("ascii").splitlines():
        fields = line.split("\t")
        if fields[0] == "token":
            _, seq, kind, full_kind, size, spaces, index, reader, file, value = fields
            value_bytes = bytes.fromhex(value) if value != "-" else b""
            reader_file = bytes.fromhex(file).decode() if file != "-" else ""
            assert len(value_bytes) == int(size)
            yield (int(seq), int(kind), int(full_kind), int(size), int(spaces), int(index),
                   int(reader), reader_file, value_bytes)


def calls_in_pp(rows):
    # Reconhece apenas os alvos explícitos do gabarito. O PP oficial
    # determina tipo, fronteiras, estado de strings e descarte de comentários.
    calls = []
    for prior, name, following in zip(rows, rows[1:], rows[2:]):
        if name[1] != 21 or following[1] != 50:
            continue
        if prior[-1].upper() in (b"FUNCTION", b"PROCEDURE"):
            continue
        target = TARGETS.get(name[-1].decode("utf-8").upper())
        if target:
            calls.append((target, name[0]))
    return calls


def calls_in_c(data):
    # Formatos fixos do -gc3 no SHA de controle. Exige símbolo seguido
    # por uma operação de chamada, além de resolver sua entrada na tabela.
    symbols = []
    calls = []
    pending = None
    for raw_line in data.decode().splitlines():
        line = raw_line.strip()
        if line.startswith('{ "'):
            symbols.append(line.split('"', 2)[1])
        elif line.startswith("hb_xvmPushFuncSymbol( symbols + "):
            symbol = line.removeprefix("hb_xvmPushFuncSymbol( symbols + ").removesuffix(" );")
            assert symbol.isdecimal(), line
            pending = TARGETS.get(symbols[int(symbol)])
        elif line.startswith(("if( hb_xvmFunction( ", "if( hb_xvmDo( ")):
            if pending:
                calls.append(pending)
            pending = None
    return calls


def execution_lines(raw):
    return [" ".join(line.split()) for line in raw.decode().splitlines() if line.strip()]


def collect(name, unit, *, defines=(), rules="-", edits=(), source_name=None,
            legacy=False, variants=((),), keep=True):
    directory = RUNS / name
    directory.mkdir()
    if legacy:
        files = {path.name: path.read_bytes() for path in OLD.glob("*.prg")}
        files["shared.ch"] = (OLD / "shared.ch").read_bytes()
        files["std-c53.ch"] = FIXTURES["std-c53.ch"]
    else:
        files = FIXTURES.copy()
        apply_edits(files, edits)
    if source_name:
        files[unit] = files[source_name]
    for filename, data in files.items():
        (directory / filename).write_bytes(data)

    flags = [f"-i{INCLUDE}", *(f"-d{define}" for define in defines)]
    if rules != "-":
        flags.append(f"-u{rules}")
    stem = Path(unit).stem
    compiler = [BIN / "harbour", unit, "-q0", "-n", *flags]
    run([*compiler, "-p", "-p+", "-gc3"], directory, "harbour.log")
    run([*compiler, "-gd", "-gc3"], directory, "dependencies.log")
    stream = run([CONTROL / "probe", INCLUDE, rules, unit,
                  "probe.ppo", "probe.ppt", *defines], directory, "probe.tsv")
    observations = {ext: (directory / f"{stem}.{ext}").read_bytes()
                    for ext in ("ppo", "ppt", "d", "c")}
    for ext in ("ppo", "ppt"):
        assert observations[ext] == (directory / f"probe.{ext}").read_bytes(), (name, ext)
    observations["probe.tsv"] = stream
    rows = list(token_rows(stream))
    calls = calls_in_pp(rows)
    emitted = calls_in_c(observations["c"])
    if keep:
        include_prefix = str(INCLUDE).encode().hex().encode()
        portable = []
        for record in stream.splitlines(keepends=True):
            if record.startswith(b"include\t" + include_prefix):
                record = record.replace(include_prefix, b"<include>".hex().encode(), 1)
            portable.append(record)
        public_stream = b"".join(portable)
        assert str(CONTROL).encode().hex().encode() not in public_stream, name
        (RESULTS / "tokens" / f"{name}.tsv").write_bytes(public_stream)
    for ext in ("ppo", "ppt", "d", "c"):
        # Evita publicar caminhos do export. A comparação usa bytes integrais.
        assert str(CONTROL).encode() not in observations[ext] or ext == "d", (name, ext)
    outputs = []
    if variants:
        modules = ["other.prg"] if legacy and unit == "main.prg" else []
        run([BIN / "hbmk2", "-quiet", "-gtstd", unit, *modules, *flags, "-oobserve"],
            directory, "hbmk2.log")
        for args in variants:
            outputs.append(execution_lines(run(["./observe", *args], directory)))
    facts = {
        "unit": unit,
        "defines": list(defines),
        "rules": rules,
        "pp_calls": calls,
        "emitted": emitted,
        "runtime_args": list(variants),
        "output": outputs,
    }
    if keep:
        facts["ppt"] = observations["ppt"].decode().splitlines()
        facts["dependencies"] = observations["d"].decode().replace(str(INCLUDE), "<include>").splitlines()
    return facts, observations


def assert_calls(facts, expanded, emitted, executed):
    assert [call[0] for call in facts["pp_calls"]] == list(expanded), facts
    assert facts["emitted"] == list(emitted), facts
    assert [output[-1] for output in facts["output"]] == list(executed), facts


def equivalence(left, right):
    return {key: value == right[key] for key, value in left.items()}


def main():
    coordinates = locations()
    write_json("coordinates.json", coordinates)
    assert FIXTURES["layout.prg"].count(b"\r\n") == 8
    layout_line = FIXTURES["layout.prg"].splitlines(keepends=True)[3]
    raw_lex = run([CONTROL / "probe", "--lex", layout_line + b"SECOND()"], RUNS)
    lex = list(token_rows(raw_lex))
    assert all(not row[7] and row[6] == 0 for row in lex)
    assert len([row for row in lex if row[-1] == b"Tick"]) == 2
    assert b"SECOND" not in [row[-1] for row in lex]
    assert any(row[1] == 41 and row[-1] == "é Tick()".encode() for row in lex)
    (RESULTS / "tokens" / "lex-layout.tsv").write_bytes(raw_lex)

    cases = {}
    mutations = {}

    def case(label, unit, expanded, emitted, executed, **kwargs):
        facts, evidence = collect(label, unit, **kwargs)
        assert_calls(facts, expanded, emitted, executed)
        cases[label] = facts
        return evidence

    def mutate(label, unit, edits, expanded, emitted, executed, **kwargs):
        name = "mutation-" + label
        directory = RUNS / name
        originals = {INTERVALS[edited][0] for edited, _ in edits}
        try:
            facts, _ = collect(name, unit, edits=edits, keep=False, **kwargs)
            assert_calls(facts, expanded, emitted, executed)
            mutations[label] = {"edits": edits, **facts}
        finally:
            for filename in originals:
                (directory / filename).write_bytes(FIXTURES[filename])
            if source_name := kwargs.get("source_name"):
                (directory / unit).write_bytes(FIXTURES[source_name])

    case("one", "one.prg", "T", "T", ["T"])
    mutate("one-left", "one.prg", (("one", "LeftHit"),), "L", "L", ["L"])
    direct = case("direct", "comparison.prg", "TT", "TT", ["TT"], source_name="direct.prg")
    duplicate = case("duplicate", "comparison.prg", "TT", "TT", ["TT"], source_name="duplicate.prg")
    assert equivalence(direct, duplicate) == {
        "ppo": True, "ppt": False, "d": True, "c": True, "probe.tsv": True,
    }
    for label, expanded in (("direct-first", "LT"), ("direct-second", "TL"), ("duplicate", "LL")):
        original = "duplicate.prg" if label == "duplicate" else "direct.prg"
        mutate(label, "comparison.prg", ((label, "LeftHit"),), expanded, expanded, [expanded],
               source_name=original)

    swap = (("pair-marker-first", "b"), ("pair-marker-second", "a"))
    pair = case("pair", "pair.prg", "TT", "TT", ["TT"])
    swapped = case("pair-swapped", "pair.prg", "TT", "TT", ["TT"], edits=swap)
    assert all(equivalence(pair, swapped).values())
    for label, regular, reversed_ in (("pair-first", "LT", "TL"), ("pair-second", "TR", "RT")):
        replacement = "LeftHit" if label == "pair-first" else "RightHit"
        edit = ((label, replacement),)
        mutate(label, "pair.prg", edit, regular, regular, [regular])
        mutate(label + "-swapped", "pair.prg", (*swap, *edit), reversed_, reversed_, [reversed_])

    for profile, defines, base in (("single", (), "TR"), ("repeat", ("REPEAT",), "TTL")):
        for unit in ("a", "b"):
            label = f"unit-{unit}-{profile}"
            filename = f"unit_{unit}.prg"
            facts = case(label, filename, base, base, [base], defines=defines)
            assert b"shared.ch profile.ch functions.ch" in facts["d"]
            for edited_unit in ("a", "b"):
                edited_result = "LR" if profile == "single" else "LLL"
                arg_result = edited_result if unit == edited_unit else base
                mutate(label + f"-arg-{edited_unit}", filename, ((f"unit-{edited_unit}", "LeftHit"),),
                       arg_result, arg_result, [arg_result], defines=defines)
            for target, sentinel in (("single", "LeftHit"), ("repeat", "RightHit")):
                rule_result = {"single": "TL", "repeat": "TTR"}[profile] if profile == target else base
                mutate(label + "-rule-" + target, filename, ((f"profile-{target}", sentinel),),
                       rule_result, rule_result, [rule_result], defines=defines)

    nested = case("nested", "nested.prg", "LT", "LT", ["LT"])
    assert b"(concatenate) >LeftHit<" in nested["ppt"]
    for label, new, order in (("nested-left", "Right", "RT"), ("nested-right", "Alt", "AT"),
                              ("nested-literal", "RightHit", "LR")):
        mutate(label, "nested.prg", ((label, new),), order, order, [order])

    case("layout", "layout.prg", "TT", "TT", ["TT"])
    for label, order in (("layout-first", "LT"), ("layout-second", "TL"),
                         ("layout-string", "TT"), ("layout-comment", "TT")):
        mutate(label, "layout.prg", ((label, "LeftHit"),), order, order, [order])

    args = ((), ("false",))
    case("fold-constant", "fold.prg", "TR", "T", ["T", "T"], variants=args)
    case("fold-variable", "fold.prg", "TR", "TR", ["T", "R"],
         defines=("VARIABLE",), variants=args)
    mutate("fold-constant-dead", "fold.prg", (("fold-constant-dead", "LeftHit"),),
           "TL", "T", ["T", "T"], variants=args)
    mutate("fold-constant-live", "fold.prg", (("fold-constant-live", "LeftHit"),),
           "LR", "L", ["L", "L"], variants=args)
    mutate("fold-variable-other", "fold.prg", (("fold-variable-other", "LeftHit"),),
           "TL", "TL", ["T", "L"], defines=("VARIABLE",), variants=args)
    mutate("fold-variable-live", "fold.prg", (("fold-variable-live", "LeftHit"),),
           "LR", "LR", ["L", "R"], defines=("VARIABLE",), variants=args)

    for profile, rules, arity in (("builtin", "-", 3), ("std", "std.ch", 2),
                                  ("c53", "std-c53.ch", 3)):
        label = f"seek-{profile}"
        facts, evidence = collect(label, "seek.prg", legacy=True, rules=rules)
        cases[label] = facts
        assert [call[0] for call in facts["pp_calls"]] == ["DBSEEK"] * 2, facts
        assert facts["emitted"] == ["DBSEEK"] * 2, facts
        assert facts["output"] == [["DBFNTX found", "DBF error 30"]], facts
        seek_lines = [line for line in evidence["ppo"].splitlines() if b"dbSeek(" in line]
        assert len(seek_lines) == 2 and all(line.count(b"iif(") == arity - 1 for line in seek_lines)
        cases[label]["seek_expansions"] = [line.decode().strip() for line in seek_lines]

    standalone = RUNS / "hbpp-standalone"
    standalone.mkdir()
    (standalone / "seek.prg").write_bytes((OLD / "seek.prg").read_bytes())
    run([BIN / "hbpp", "seek.prg", f"-i{INCLUDE}", f"-u{INCLUDE / 'std.ch'}", "-w"],
        standalone, "hbpp.log")
    standalone_lines = [
        line.strip() for line in (standalone / "seek.ppo").read_text().splitlines()
        if "dbSeek(" in line
    ]
    assert standalone_lines == cases["seek-std"]["seek_expansions"]

    regression, _ = collect("double-upstream-01", "main.prg", legacy=True,
                            defines=("LOCAL_CHOICE",), variants=(("RuntimeOld",),))
    assert [call[0] for call in regression["pp_calls"]] == ["REMOVED", "NUMBER", "NUMBER"]
    assert regression["emitted"] == ["NUMBER", "NUMBER"]
    assert "duplicate=6" in regression["output"][0]
    cases["double-upstream-01"] = regression

    origins = {
        "one": [["one"]],
        "direct": [["direct-first"], ["direct-second"]],
        "duplicate": [["duplicate"], ["duplicate"]],
        "pair": [["pair-first"], ["pair-second"]],
        "pair-swapped": [["pair-second"], ["pair-first"]],
        "nested": [["nested-left", "nested-right"], ["nested-literal"]],
        "layout": [["layout-first"], ["layout-second"]],
        "fold-constant": [["fold-constant-live"], ["fold-constant-dead"]],
        "fold-variable": [["fold-variable-live"], ["fold-variable-other"]],
    }
    for unit in ("a", "b"):
        origins[f"unit-{unit}-single"] = [[f"unit-{unit}"], ["profile-single"]]
        origins[f"unit-{unit}-repeat"] = [[f"unit-{unit}"], [f"unit-{unit}"], ["profile-repeat"]]
    assert all(len(mapping) == len(cases[label]["pp_calls"]) for label, mapping in origins.items())
    coverage = sum(len(facts["pp_calls"]) for facts in cases.values())
    assert coverage == 36
    assert sum(map(len, origins.values())) == 27

    write_json("observations.json", {
        "cases": cases,
        "mutations": mutations,
        "physical_origins_by_reexecution": origins,
        "direct_vs_duplicate_bytes": equivalence(direct, duplicate),
        "pair_vs_swapped_bytes": equivalence(pair, swapped),
        "comparison_sha256": {
            label: {ext: hashlib.sha256(data).hexdigest() for ext, data in evidence.items()}
            for label, evidence in (("direct", direct), ("duplicate", duplicate),
                                    ("pair", pair), ("pair-swapped", swapped))
        },
        "standalone_seek": standalone_lines,
    })
    print(f"{len(cases)} casos/perfis e {len(mutations)} mutações; PPO/PPT A=B em todos")


def check_sources():
    entries = (CONTROL / "blobs").read_text().splitlines()
    for entry in entries:
        info, name = entry.split("\t")
        data = (SOURCE / name).read_bytes()
        if name.endswith(".bat"):
            data = data.replace(b"\r\n", b"\n")
        digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        assert digest == info.split()[2], name
    return len(entries)


if __name__ == "__main__":
    main()
    test = run([BIN / "hbtest"], RUNS, "hbtest.log")
    totals = [line for line in execution_lines(test) if line.startswith("Test calls")]
    assert totals == ["Test calls passed: 5033 ( 100.00 % )", "Test calls failed: 0 ( 0.00 % )"], totals
    write_json("verification.json", {
        "hbtest": totals,
        "source_blobs_verified_after_build_and_tests": check_sources(),
        "harbour": run([BIN / "harbour", "-build"], RUNS).decode().splitlines()[:2],
    })
    print(totals)
