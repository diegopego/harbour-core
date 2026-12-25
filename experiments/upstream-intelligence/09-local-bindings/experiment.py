"""Build and collect the official streams and the additional native events."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import shutil
import sys

LAB = Path(__file__).resolve().parent
ROOT, AREA = map(Path, sys.argv[1:3])
UP07 = LAB.parent / "07-declarations"
UP08 = LAB.parent / "08-composite-origins"
sys.path[:0] = [str(UP08), str(UP07)]
spec = importlib.util.spec_from_file_location("up07_measure", UP07 / "measure.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
old = previous.old

from build import parser_tables, token_codes
from collect import KEYWORD, Sources
from link import build as build08
from provenance import Trace, classification, fragments

FIXTURES = LAB / "fixtures"


def build(folder):
    info = build08(previous, UP08, folder)
    directory = folder / "binding"
    directory.mkdir()
    observed = folder / "observed"
    for name in ("harbour.y", "hbmain.c"):
        shutil.copyfile(observed / name, directory / name)
    for name in ("hbcomp.c", "exproptb.c"):
        shutil.copyfile(ROOT / "src/compiler" / name, directory / name)
    shutil.copyfile(ROOT / "include/hbexprb.c", directory / "hbexprb.c")
    for name in ("harbour.y", "hbmain.c", "hbcomp.c", "hbexprb.c"):
        old.patch(directory / name, LAB / (name + ".patch"), directory)
    bison = old.run(["bison", "-d", "-o", "harboury.c", "harbour.y"], directory)
    assert parser_tables(directory / "harboury.c") == parser_tables(observed / "harboury.c")
    assert token_codes(directory / "harboury.h") == token_codes(observed / "harboury.h")
    flags = [*old.FLAGS, f"-I{ROOT / 'include'}", f"-I{UP07}", f"-I{LAB}"]
    objects = []
    for name in ("harboury", "hbmain", "hbcomp", "exproptb"):
        old.run(["gcc", *flags, "-include", "bindings.h", "-c", name + ".c",
                 "-o", name + ".o"], directory)
        objects.append(directory / (name + ".o"))
    libraries = [f"-L{old.LIB}", *[f"-l{name}" for name in old.ARCHIVES], "-lm", "-lrt"]
    watched = {**info["composite"]["providers"], "hb_comp_new": "/hbcomp.o",
               "hb_comp_ExprTable": "/exproptb.o", "hb_compVariableFind": "/hbmain.o"}
    excluded = [*info["composite"]["excluded"], "libhbcplr.a(hbcomp.o)", "libhbcplr.a(exproptb.o)"]
    switches = ",".join(f"--trace-symbol={symbol}" for symbol in watched)
    mapping = directory / "link.map"
    linked = old.run(["gcc", old.MAIN, folder / "ppcore.o", observed / "complex.o",
                      *objects, *libraries, f"-Wl,-Map,{mapping},{switches}",
                      "-o", folder / "with-bindings"], directory)
    link_lines = linked.stderr.decode().splitlines()
    for symbol, provider in watched.items():
        definitions = [line for line in link_lines if line.endswith(f": definition of {symbol}")]
        assert len(definitions) == 1 and f"{provider}: definition" in definitions[0], (symbol, definitions)
    assert all(member not in mapping.read_text() for member in excluded)
    for name in ("hbcomp", "exproptb"):
        member = old.run(["ar", "p", old.LIB / "libhbcplr.a", name + ".o"], directory).stdout
        path = ROOT / "src/compiler/obj/linux/gcc" / (name + ".o")
        assert member == path.read_bytes()
        info["inputs_sha256"][path.relative_to(ROOT).as_posix()] = old.digest(path)
    info["bindings"] = {
        "providers": watched, "excluded": excluded, "flags": [*old.FLAGS, "-include", "bindings.h"],
        "parser_tables_and_tokens_equal_to_B": True, "bison_stderr": bison.stderr.decode(),
        "generated_parser": {name: old.digest(directory / name) for name in ("harboury.c", "harboury.h")},
        "binary": old.channel((folder / "with-bindings").read_bytes()),
        "inputs_sha256": {path.name: old.digest(path) for path in sorted(LAB.glob("*.patch")) +
                          [LAB / "bindings.h", LAB / "bindings.inc"]},
    }
    return info


def native_variables(raw):
    declarations, expressions = {}, {}
    for event_id, line in enumerate(raw.decode("ascii").splitlines(), 1):
        event, identifier, *fields = line.split("\t")
        ident = int(identifier)
        if event == "decl":
            seq, category, scope, errors = fields
            assert ident == len(declarations) + 1
            declarations[ident] = dict(id=ident, sequence=int(seq), category=category,
                                       declaration_scope=int(scope), errors_before=int(errors))
        elif event == "insert":
            owner, inserted, slot, line, errors = map(int, fields)
            item = declarations[ident]
            assert "inserted" not in item
            item.update(function=owner, inserted=bool(inserted), slot=slot, compiler_line=line,
                        errors_after=errors)
        elif event == "expr":
            seq, owner = map(int, fields)
            assert ident == len(expressions) + 1
            expressions[ident] = dict(id=ident, sequence=seq, function=owner, events=[])
        elif event == "end":
            assert "end" not in expressions[ident]
            expressions[ident]["end"], = fields
        elif event == "fold":
            read, = map(int, fields)
            if ident and read:
                assert "end" not in expressions[ident] and "end" not in expressions[read]
                assert "fold" not in expressions[ident] and "fold" not in expressions[read]
                expressions[ident]["fold"] = {"event": event_id, "role": "W", "other": read}
                expressions[read]["fold"] = {"event": event_id, "role": "R", "other": ident}
        elif event == "resolve":
            owner, target, slot, scope = map(int, fields[:4])
            assert "end" not in expressions[ident]
            expressions[ident]["events"].append(dict(id=event_id, function=owner, target=target,
                                                      slot=slot, scope=scope, access=fields[4]))
        else:
            raise ValueError(event)
    assert all("inserted" in item for item in declarations.values())
    assert all("end" in item for item in expressions.values())
    return list(declarations.values()), list(expressions.values())


def collect(folder, cwd, unit, profile, options=(), registry_only=False):
    directory = folder / f"{Path(unit).stem}-{profile}"
    directory.mkdir()
    runs, flows = {}, {}
    for mode, binary in (("A", old.BIN), ("B", folder / "composite"),
                         ("C", folder / "with-bindings"), ("D", folder / "D")):
        paths = {key: directory / f"{mode}.{key}" for key in ("native", "returns", "origins", "variables")}
        runs[mode] = old.public(cwd, binary, unit, options, directory / "output",
                                UP07_EVENTS=str(paths["native"]), UP06_EVENTS=str(paths["returns"]),
                                UP03_EVENTS=str(paths["origins"]), UP09_EVENTS=str(paths["variables"]))
        (directory / "output").rename(directory / mode)
        flows[mode] = {key: path.read_bytes() if path.exists() else b"" for key, path in paths.items()}

    def stable(raw):
        return b"".join(line for line in raw.splitlines(keepends=True) if not line.startswith(b"reuse\t"))

    parity = {mode: {"status": status == runs["A"][0],
                     **{key: raw == runs["A"][1][key] for key, raw in channels.items()}}
              for mode, (status, channels) in runs.items() if mode != "A"}
    same = {key: flows["B"][key] == flows["C"][key] for key in ("native", "returns")}
    same["origins_without_allocator_reuse"] = stable(flows["B"]["origins"]) == stable(flows["C"]["origins"])
    status = runs["A"][0]
    decoded = old.parse_events(flows["C"]["returns"])
    sources = Sources(cwd, cwd)
    sources.read(unit)
    for phase, path in decoded["opened"]:
        if phase == "unit":
            sources.read(path)
    try:
        rows = old.rows_from(decoded)
    except ValueError as error:
        raise ValueError((unit, profile, decoded["returns"]["unit"][-20:],
                          runs["C"][0], runs["C"][1]["stderr"])) from error
    pp = {seq: (kind, value) for seq, kind, value in rows}
    trace = Trace(flows["C"]["origins"], len(rows), sources)
    if cwd == ROOT:
        for path, meta in sources.files.items():
            blob = old.run(["git", "cat-file", "blob", f"{old.UPSTREAM}:{path}"], ROOT).stdout
            assert old.sha256(blob) == meta["sha256"], path
    valid = (status == 0 and all(all(pair.values()) for pair in parity.values()) and
             all(same.values()) and decoded["unit"] == unit and not decoded["returns"]["initialization"]
             and decoded["returns"]["unit"][-1:] == [None]
             and all(raw is not None for raw in runs["A"][1].values()))
    additions, functions, lex = previous.native_events(flows["C"]["native"])
    declarations, expressions = native_variables(flows["C"]["variables"])
    if registry_only:
        declarations, expressions = [], []
    observed_roots = set()

    def position(seq):
        token = lex.get(seq)
        if not token or not token["lexer_name"] or pp.get(seq, (None,))[0] != KEYWORD:
            return {"sequence": seq, "classification": "desconhecida", "fragments": [],
                    "reason": "sem_entrega_lexica_de_identificador"}
        identifier = trace.outputs[seq]
        value = pp[seq][1]
        observed_roots.add(identifier)
        parts = fragments(trace.slice([identifier]), identifier, value)
        for part in parts:
            if origin := part["origin"]:
                origin["line"] = sources.content[origin["path"]].count(b"\n", 0, origin["range"][0]) + 1
        return {"sequence": seq, "identity": identifier, "pp_hex": value.hex(), **token,
                "classification": classification(parts), "fragments": parts}

    for function in functions:
        add = additions.get(function["add_id"])
        if function["accepted"] and not function["synthetic"]:
            function["origin"] = position(add["sequence"])
        function["parser_add"] = add
    trusted_functions = {row["id"] for row in functions if row["accepted"] and not row["synthetic"]}
    declaration_index = {item["id"]: item for item in declarations}
    for item in declarations:
        item["origin"] = position(item["sequence"])
        item["eligible"] = (valid and item["inserted"] and item["function"] in trusted_functions
                            and item["errors_before"] == item["errors_after"]
                            and "identity" in item["origin"])
    expression_index = {item["id"]: item for item in expressions}
    for item in expressions:
        item["origin"] = position(item["sequence"])
        events = item["events"]
        fold = item.get("fold")
        fused = []
        if fold:
            source = item if fold["role"] == "W" else expression_index[fold["other"]]
            fused = [event for event in source["events"] if event["access"] == "read-write"]
            if fused:
                item["fused_evidence"] = [{"expression": source["id"], "resolution": event["id"],
                                            "fold": fold["event"]} for event in fused]
                events = fused
        targets = {event["target"] for event in events}
        target = declaration_index.get(next(iter(targets))) if len(targets) == 1 else None
        linked = (valid and target and target["eligible"] and "identity" in item["origin"] and
                  item["function"] == target["function"] and
                  all(event["function"] == item["function"] for event in events))
        item["declaration"] = target["id"] if linked else None
        roles = {event["access"] for event in events}
        item["access"] = {frozenset({"read"}): "R", frozenset({"write"}): "W",
                          frozenset({"read", "write"}): "RW",
                          frozenset({"read-write"}): "RW"}.get(frozenset(roles), "?") if valid else "?"
        if valid and fused:
            item["access"] = fold["role"]
        item["reason"] = (
            "unidade_invalida_ou_sem_paridade" if not valid else
            "sem_entrega_lexica_de_identificador" if "identity" not in item["origin"] else
            "sem_gerador_observado" if not events else
            "alvos_em_conflito" if len(targets) > 1 else
            "escopo_ou_declaracao_fora_do_recorte" if not linked else None)

    raw = flows["C"]["variables"]
    return {
        "unit": unit, "profile": profile, "options": ["-q0", "-n", "-p<output>/", "-p+", "-gc3",
                                                         *options, "-o<output>/"],
        "valid": valid, "parity": parity, "B_equals_C": same, "files": sources.files,
        "revision": old.sha256(old.encode(sorted(sources.files.items()))),
        "runs": {mode: {"status": code, "channels": {key: old.channel(data) for key, data in channels.items()},
                        "diagnostic": channels["stderr"].decode(errors="backslashreplace")}
                 for mode, (code, channels) in runs.items()},
        "flow_hashes": {name: old.channel(stable(data) if name == "origins" else data)
                        for name, data in flows["C"].items()},
        "return_count": len(rows), "join_count": trace.joins,
        "volume": {"bytes": len(raw), "events": dict(Counter(line.split("\t", 1)[0]
                                                            for line in raw.decode().splitlines()))},
        "functions": functions, "declarations": declarations, "uses": expressions,
        "registry_only": registry_only, "provenance_nodes": trace.slice(sorted(observed_roots)),
    }


def inputs(folder):
    fixtures = folder / "inputs"
    fixtures.mkdir()
    for path in FIXTURES.glob("*.prg"):
        shutil.copyfile(path, fixtures / path.name)
    shutil.copyfile(UP08 / "fixtures/join.ch", fixtures / "join.ch")
    for name in ("slots", "double", "invalid", "joined", "partial"):
        opts = {"double": ("-w2",), "partial": ("-dFRAGMENT=Tail",)}.get(name, ())
        yield fixtures, name + ".prg", "original", opts
    from evaluate09 import rename_slots
    renamed = folder / "renamed"
    renamed.mkdir()
    (renamed / "slots.prg").write_bytes(rename_slots((fixtures / "slots.prg").read_bytes()))
    yield renamed, "slots.prg", "renomeado", ()
    for unit in ("src/rtl/alert.prg", old.REAL):
        yield ROOT, unit, "original", ("-iinclude",), unit == old.REAL


def run_round(folder):
    from evaluate09 import evaluate
    from bindings import integrity
    info = build(folder)
    cases = [collect(folder, *args) for args in inputs(folder)]
    for case in cases:
        case["integrity"] = integrity(case)
    return {"schema": 1, "build": info, "cases": cases, "evaluation": evaluate(cases, folder, old)}


def main():
    args = sys.argv[3:]
    assert args in ([], ["--record"])
    assert not old.git("diff", "--name-only", old.UPSTREAM, "--", "src", "include", "config", "Makefile")
    assert not old.git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config")
    assert (ROOT / "SPIKE-MAIN.md").read_bytes() == (LAB / "SPEC.md").read_bytes()
    before = old.prior.prior.snapshot()
    rounds = []
    try:
        for name in ("one", "two"):
            folder = AREA / name
            folder.mkdir()
            rounds.append(run_round(folder))
    finally:
        assert old.prior.prior.snapshot() == before, "mudança no checkout, índice ou ignorados"
    first, second = (old.encode(data) for data in rounds)
    assert first == second, "as rodadas diferem"
    repeat = {"rounds": 2, "identical": True, "sha256": old.sha256(first),
              "ignored_files_checked": len(before[1])}
    for name, data in (("observations.json", first), ("repeat.json", old.encode(repeat))):
        path = LAB / "results" / name
        if args == ["--record"]:
            path.write_bytes(data)
        else:
            assert path.read_bytes() == data, name
    print("Duas rodadas idênticas. Checkout, índice e ignorados conferidos.")


if __name__ == "__main__":
    main()
