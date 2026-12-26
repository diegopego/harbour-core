"""Gabaritos de escopos, STATIC, capturas, chamadas e proveniência."""
from contextlib import closing

from build import LAB, ROOT
from live import db_open
import test_live as op

POSITIONS = {
    (3, 8): ("MODULE_STATIC", [(31, 11, "R")], True),
    (3, 27): ("MODULE_STATIC", [(31, 40, "R")], True),
    (6, 11): ("FUNCTION_STATIC", [(21, 11, "R")], True),
    (7, 10): ("LOCAL", [(8, 4, "RW"), (8, 21, "R"), (9, 4, "W"), (9, 13, "R"),
                       (10, 6, "RW"), (11, 4, "RW"), (13, 36, "R"), (15, 19, "A"),
                       (16, 19, "A"), (18, 15, "R")], True),
    (12, 17): ("BLOCK_PARAMETER", [(12, 33, "R")], False),
    (13, 21): ("BLOCK_PARAMETER", [(13, 44, "R")], False),
    (17, 19): ("BLOCK_PARAMETER", [(18, 7, "RW"), (19, 22, "R")], False),
    (26, 26): ("PARAMETER", [(27, 4, "W"), (27, 13, "R")], False),
}
CALLS = {
    (8, 13): ("call", (23, 17), (5, 10)),
    (12, 25): ("call", (23, 17), (12, 14)),
    (13, 28): ("call", (23, 17), (13, 18)),
    (19, 14): ("call", (23, 17), (17, 16)),
    (14, 11): ("function_ref", (23, 17), (5, 10)),
    (15, 7): ("call", (26, 18), (5, 10)),
    (16, 4): ("call", None, (5, 10)),
    (21, 26): ("call", (30, 10), (5, 10)),
}


def position(row):
    return row["line"], row["column"]


def span(source, row):
    data = source.read_bytes()
    begin, end = row["interval"]
    prefix = data[:begin]
    assert position(row) == (prefix.count(b"\n") + 1, begin - prefix.rfind(b"\n"))
    return data[begin:end].upper().decode("ascii")


def check_call(area, source, point, spec, profile):
    kind, target, owner = spec
    answer = op.at(area, source, point, "--profile", profile)
    call = answer["invocation"]
    assert position(call) == point and call["kind"] == kind and position(call["owner"]) == owner, answer
    assert span(source, call) == call["name"], call
    if target:
        dest = call["destination"]
        assert answer["binding"] == "comprovado" and position(dest) == target, answer
        assert span(source, dest) == call["name"], call
    else:
        assert answer["binding"] == "desconhecido" and call["destination"] is None, answer
    return call


def fixture(area, source, profile):
    selected = ("--profile", profile)
    variables = {}
    for decl, (category, uses, initialized) in POSITIONS.items():
        answer = op.at(area, source, decl, *selected)
        row = answer["declaration"]
        assert answer["binding"] == "comprovado" and row["category"] == category, answer
        assert position(row) == decl and span(source, row) == row["name"], answer
        assert ("initialization" in row) == initialized, answer
        assert op.references(answer) == uses, answer
        assert len(set(op.references(answer))) == answer["count"], answer
        inverse = op.cli(area, "refs", source, row["identity"], *selected)[0]
        assert inverse["references"] == answer["references"], inverse
        for line, column, access in uses:
            use = op.at(area, source, (line, column), *selected)
            assert use["declaration"] == row and use["occurrence"]["access"] == access, use
            assert span(source, use["occurrence"]) == row["name"], use
        variables[str(decl)] = answer
    assert len({answer["declaration"]["identity"] for answer in variables.values()}) == len(POSITIONS)
    calls = [check_call(area, source, point, spec, profile) for point, spec in CALLS.items()]
    incoming = op.cli(area, "calls", source, "--direction", "incoming", "--name", "helper",
                      "--kind", "call", *selected)[0]
    assert [position(row) for row in incoming["items"]] == [(8, 13), (12, 25), (13, 28), (19, 14)], incoming
    ref = op.cli(area, "calls", source, "--direction", "incoming", "--at", 23, 17,
                 "--kind", "function_ref", *selected)[0]
    assert [position(row) for row in ref["items"]] == [(14, 11)], ref
    outgoing = op.cli(area, "calls", source, "--at", 13, 18, *selected)[0]
    assert [position(row) for row in outgoing["items"]] == [(13, 28)], outgoing
    functions = op.cli(area, "functions", source, *selected)[0]["items"]
    assert [(row["name"], row["category"], row["static"], row["origin"]) for row in functions] == [
        ("ENTRY", "FUNCTION", False, "comprovada"), ("HELPER", "FUNCTION", True, "comprovada"),
        ("WORKER", "PROCEDURE", True, "comprovada"), ("MODULEREADER", "FUNCTION", False, "comprovada"),
        ("LOCAL_CALLEE", "FUNCTION", True, "incompleta"),
    ], functions
    listed = op.cli(area, "symbols", source, "--name", "Entry", *selected)[0]["items"]
    assert {row["category"] for row in listed} == {"PARAMETER", "LOCAL", "FUNCTION_STATIC"}, listed
    captures = op.cli(area, "captures", source, *selected)[0]["items"]
    target = variables[str((7, 10))]["declaration"]["identity"]
    assert [(position(row["holder"]), row["declaration"]["identity"], row["slot"], row["emitted_slot"])
            for row in captures] == [((13, 14), target, -1, 2), ((17, 16), target, -1, 2)], captures
    nested = op.at(area, source, (13, 36), "--details", *selected)
    assert nested["occurrence"]["captures"] == [captures[0]["identity"]], nested
    assert nested["lexical_owner"]["parent"] == captures[0]["holder"]["identity"], nested
    for point in ((21, 43), (31, 26), (33, 17)):
        answer = op.at(area, source, point, *selected)
        op.abstains(answer, "atual")
        assert answer["binding"] == "desconhecido" and "origem expandida" in answer["reason"], answer
    evidence = op.cli(area, "verify", source, "--details", *selected)[0]["provenance"]
    incomplete = evidence["incomplete_origins"]
    graph = evidence["origin_graph"]
    synthetic = next(row for row in incomplete if row["kind"] == "call" and row["name"] == "LOCAL_CALLEE")
    assert functions[-1]["identity"].endswith(f":{synthetic['target']}"), synthetic
    expanded = [row for row in incomplete if row["kind"] == "uso" and row["name"] == "MODULE_VALUE"]
    assert expanded and all(graph[str(row["origin"])]["kind"] == "define" for row in expanded), expanded
    assert graph[str(synthetic["origin"])]["kind"] == "join", synthetic
    assert {row["kind"] for row in graph.values()} >= {"physical", "argument", "literal", "join", "translate", "define"}
    assert any(row.get("file", "").endswith("unit.ch") for row in graph.values())
    return dict(variables=variables, calls=calls, captures=captures, functions=functions,
                incomplete_origins=incomplete, origin_graph=graph)


def acceptance(area, build_data, report):
    source = LAB / "fixtures/unit.prg"
    results = report["results"]
    results["intramodulo"] = {}
    for mode in (0, 3):
        name = f"intramodulo-gc{mode}"
        config = op.recipe(area, source, [], [], mode)
        results["paridade"][name] = op.parity(area, build_data, config, name)
        indexed, timing = op.cli(area, "index", source, "--mode", mode)
        profile = indexed["profile"]
        report["profiles"][profile] = name
        results["intramodulo"][name] = fixture(area, source, profile)
        _, query = op.cli(area, "at", source, 13, 36, "--profile", profile)
        _, use = op.cli(area, "calls", source, "--name", "Helper", "--direction", "incoming",
                        "--profile", profile)
        report["timings"][name] = dict(index=timing, collect_ms=indexed["collection"]["collect_ms"],
                                       import_ms=indexed["import_ms"], at=query, calls=use)

    def corrupt(raw, kind, field, value):
        rows = raw.splitlines(keepends=True)[:-1]
        index = next(i for i, row in enumerate(rows) if row.startswith(kind + b"\t"))
        columns = rows[index].split(b"\t")
        columns[field] = value
        rows[index] = b"\t".join(columns)
        return op.repair_footer(raw, rows)

    for prefix, field, value, message in (
        (b"capture", 2, b"999999", "descritor de captura incompatível"),
        (b"pp-step", 3, b"999999", "aresta de origem do PP incompatível"),
        (b"invoke", 2, b"999999", "chamada pendente ou incompatível"),
    ):
        observed = op.collect(area, op.recipe(area, source, [], [], 0))
        results["intramodulo"][prefix.decode()] = op.invalid_observation(
            area, observed["ticket"], lambda raw: corrupt(raw, prefix, field, value), message, True)
        assert op.cli(area, "verify", source, "--profile", observed["profile"])[0]["generation"] < observed["ticket"]

    invalid = LAB / "fixtures/invalid-capture.prg"
    results["paridade"]["outer-param"] = op.parity(area, build_data, op.recipe(area, invalid, [], [], 0),
                                                   "outer-param", 1)
    rejected = op.cli(area, "index", invalid, code=2)[0]
    assert rejected["reason"] == "compilação inválida" and "E0005" in rejected["collection"]["diagnostics"], rejected
    results["intramodulo"]["outer-param"] = rejected["reason"]

    introspect = LAB / "fixtures/introspect.prg"
    results["paridade"]["introspect"] = op.parity(area, build_data, op.recipe(area, introspect, [], [], 0),
                                                   "introspect")
    indexed = op.cli(area, "index", introspect)[0]
    report["profiles"][indexed["profile"]] = "metadados de parâmetro"
    unknown_access = op.at(area, introspect, (2, 25), "--details")
    assert position(unknown_access["declaration"]) == (1, 22), unknown_access
    assert unknown_access["binding"] == "comprovado" and unknown_access["occurrence"]["access"] == "U"
    assert unknown_access["references"][0]["native_events"] == {"Q": 1}, unknown_access
    results["intramodulo"]["acesso-indeterminado"] = {
        key: unknown_access[key] for key in ("declaration", "occurrence", "references")}
    lexical = LAB / "fixtures/lexical-gap.prg"
    results["paridade"]["lexical-gap"] = op.parity(area, build_data, op.recipe(area, lexical, [], [], 0),
                                                    "lexical-gap")
    indexed = op.cli(area, "index", lexical)[0]
    report["profiles"][indexed["profile"]] = "quadro sem pai lexical confirmado"
    no_frame = op.at(area, lexical, (2, 15))
    no_binding = op.at(area, lexical, (3, 14))
    assert no_frame["binding"] == no_binding["binding"] == "desconhecido"
    assert "proprietário lexical" in no_frame["reason"], no_frame
    results["intramodulo"]["quadro-inconclusivo"] = [no_frame, no_binding]

    self_read = op.at(area, introspect, (5, 19))
    assert position(self_read["declaration"]) == (5, 10), self_read
    assert self_read["declaration"]["initialization"]["access"] == "W", self_read
    assert op.references(self_read) == [(5, 19, "R"), (6, 11, "R")], self_read
    results["intramodulo"]["leitura-no-inicializador"] = self_read

    real = ROOT / "src/rtl/dirscan.prg"
    real_profile = next(key for key, label in report["profiles"].items() if label == "Core dirscan")
    checks = {
        (76, 11): ("call", (51, 17), (75, 10)),
        (64, 20): ("call", (51, 17), (51, 17)),
        (94, 21): ("call", (81, 10), (81, 10)),
    }
    results["intramodulo"]["dirscan"] = [check_call(area, real, point, spec, real_profile)
                                        for point, spec in checks.items()]
    captured = op.at(area, real, (66, 22), "--details", "--profile", real_profile)
    assert position(captured["declaration"]) == (55, 10) and position(captured["lexical_owner"]) == (65, 16)
    assert captured["occurrence"]["captures"]
    results["intramodulo"]["dirscan-capture"] = {
        key: captured[key] for key in ("declaration", "lexical_owner", "occurrence")}

    # First collection of this reserved source. Expected coordinates are source-derived.
    reserved = ROOT / "src/rtl/menuto.prg"
    config = op.recipe(area, reserved, [ROOT / "include"], [], 0)
    results["paridade"]["menuto-reservado"] = op.parity(area, build_data, config, "menuto-reservado")
    indexed = op.cli(area, "index", reserved, "-I", ROOT / "include")[0]
    report["profiles"][indexed["profile"]] = "menuto reservado"
    results["intramodulo"]["menuto-reservado"] = check_call(
        area, reserved, (212, 32), ("call", (301, 17), (50, 10)), indexed["profile"])
    comment = op.at(area, reserved, (217, 36))
    assert comment["binding"] == "desconhecido", comment

    with closing(db_open(area)) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    report["storage_final"] = dict(sqlite=(area / "index.sqlite").stat().st_size,
                                   streams=sum(path.stat().st_size for path in (area / "runs").glob("*/events.tsv")))
