"""Collect native declaration events and join them to the Upstream 06 stream."""
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys

from build import build
from evaluate import evaluate, interval
from declarations import registration_digest

LAB = Path(__file__).resolve().parent
ROOT, AREA = map(Path, sys.argv[1:3])
spec = importlib.util.spec_from_file_location("up06_measure", LAB.parent / "06-compiler-pp/measure.py")
sys.path.insert(0, str(Path(spec.origin).parent))
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
from collect import KEYWORD

ALERT = "src/rtl/alert.prg"
SOURCE = LAB / "fixtures"


def native_events(raw):
    added, attempts, lex = {}, {}, {}
    delivery = None
    for line in raw.decode("ascii").splitlines():
        event, *fields = line.split("\t")
        identifier = int(fields[0])
        def number(i):
            return int(fields[i])

        def word(i):
            return bytes.fromhex(fields[i]).decode("ascii")

        if event == "lex":
            delivery = {"sequence": identifier or None, "lexer_token": number(1)}
            if identifier:
                assert identifier not in lex
                lex[identifier] = {"lexer_token": number(1), "ordinary_identifier": bool(number(2)),
                                   "lexer_name": word(3) or None}
        elif event == "add":
            assert identifier == len(added) + 1
            added[identifier] = {"id": identifier, "sequence": number(1), "parser_action": bool(number(2)),
                                 "input_scope": number(3), "type_flags": number(4), "received_name": word(5),
                                 "latest_parser_delivery": delivery}
        elif event == "attempt":
            assert identifier == len(attempts) + 1
            addition = added.get(number(1))
            assert addition is not None or number(1) == 0
            flags = number(5)
            attempts[identifier] = {"id": identifier, "add_id": number(1) or None, "site": fields[2],
                                    "diagnose_rejection": bool(number(3)), "function_scope": number(4),
                                    "function_flags": flags, "candidate_name": word(6),
                                    "type": "PROCEDURE" if flags & 4 else "FUNCTION",
                                    "synthetic": not (addition and addition["parser_action"])}
        elif event == "result":
            item = attempts[identifier]
            assert "accepted" not in item
            accepted = bool(number(1))
            item.update(accepted=accepted, symbol_scope=number(2) if accepted else None,
                        registered_name=word(3) if accepted else None)
        else:
            raise ValueError(event)
    assert all("accepted" in item for item in attempts.values())
    return added, list(attempts.values()), lex


def join(attempt, additions, lex, pp_rows, physical_rows, valid):
    attempt.update(pp=None, origin=None)
    if not valid:
        attempt["reason"] = "unidade_sem_paridade_ou_invalida"
        return
    add = additions.get(attempt["add_id"])
    if attempt["synthetic"]:
        attempt["reason"] = "registro_implicito_sem_identname"
        return
    if not attempt["accepted"]:
        attempt["reason"] = "registro_rejeitado"
        return
    seq = add["sequence"]
    if seq not in lex or not lex[seq]["lexer_name"] or seq not in pp_rows:
        attempt["reason"] = "sem_identidade_lexica_validada"
        return
    kind, value = pp_rows[seq]
    if kind != KEYWORD:
        attempt["reason"] = "tipo_pp_incompativel_com_nome"
        return
    row = physical_rows.get(seq)
    attempt["pp"] = {"sequence": seq, "type": kind, "value": value.decode("ascii"),
                     **lex[seq], "identname": add["received_name"]}
    if row is None:
        attempt["reason"] = "captura_de_proveniencia_insuficiente"
        return
    attempt["pp"]["identity"] = row["identity"]
    attempt["reason"] = row["reason"]
    if row["origin"]:
        edges = row["identity"]["edges"]
        classification = "literal" if any(edge["kind"] == "literal" for edge in edges) else (
            "argumento" if edges else "direta")
        attempt["origin"] = {**row["origin"], "physical_name": row["value"],
                             "class": classification}


def case(folder, unit, cwd, profile, options, build_info):
    directory = folder / (Path(unit).stem + "-" + profile)
    directory.mkdir()
    runs, captured, traces = {}, {}, {}
    output = directory / "output"
    for mode in ("A", "D", "B", "C"):
        native, returns, origins = [directory / f"{mode}.{suffix}" for suffix in ("native", "returns", "origins")]
        binary = old.BIN if mode == "A" else folder / mode
        runs[mode] = old.public(cwd, binary, unit, options, output, UP06_EVENTS=str(returns),
                                UP03_EVENTS=str(origins), UP07_EVENTS=str(native))
        output.rename(directory / mode)
        if mode in ("B", "C"):
            captured[mode] = old.parse_events(returns.read_bytes())
            traces[mode] = origins.read_bytes()
    a_status, a_channels = runs["A"]
    comparison = {mode: {"status": status == a_status,
                         **{name: data == a_channels[name] for name, data in channels.items()}}
                  for mode, (status, channels) in runs.items() if mode != "A"}
    b, c = captured["B"], captured["C"]
    rows = old.rows_from(c)
    same_capture = b == c
    same_trace = traces["B"] == traces["C"]
    # Upstream 03's separate allocator reuse marker is diagnostic only.
    identity_events = {mode: [line for line in raw.splitlines() if not line.startswith(b"reuse\t")]
                       for mode, raw in traces.items()}
    context = {"unit": unit, "profile": profile, "upstream": old.UPSTREAM,
               "working_directory": "checkout" if cwd == ROOT else "fixture",
               "options": ["-q0", "-n", "-p<output>/", "-p+", "-gc3", *options, "-o<output>/"],
               "rules": "embutidas", "dynamic_defines": True, "queries": c["queries"],
               "build": build_info["inputs_sha256"]["bin/linux/gcc/harbour"],
               "instrumented_builds": {name: build_info["links"][name]["binary"]["sha256"]
                                       for name in ("B", "C")}}
    includes = [b"include\t" + os.fsencode(path).hex().encode()
                for phase, path in c["opened"] if phase == "unit" and path != unit]
    origin_error = None
    try:
        index = old.collect(context, {"status": a_status, "tsv": b"\n".join(includes)},
                            traces["C"], lambda _: rows, old.prior.ProcessTrace, cwd, cwd, memory=False)
        assert set(index["files"]) == {path for phase, path in c["opened"] if phase == "unit"}
        if cwd == ROOT:
            for path, meta in index["files"].items():
                blob = old.run(["git", "cat-file", "blob", f"{old.UPSTREAM}:{path}"], ROOT).stdout
                assert old.sha256(blob) == meta["sha256"], path
    except (AssertionError, ValueError, KeyError, UnicodeError) as error:
        origin_error = f"{type(error).__name__}: {error}"
        index = {"revision": None, "files": {}, "records": []}

    coverage = old.compare(index["records"], old.projection(old.rows_from(b)))
    parity = all(all(parts.values()) for parts in comparison.values()) and same_capture
    status = next((status for status, _ in runs.values() if status), 0)
    valid = (status == 0 and parity and c["unit"] == unit and not c["returns"]["initialization"]
             and c["returns"]["unit"][-1:] == [None] and all(value is not None for value in a_channels.values()))
    physical_rows = ({row["seq"]: row for row in index["records"]}
                     if origin_error is None and coverage["same_sequence"]
                     and identity_events["B"] == identity_events["C"] else {})
    additions, attempts, lex = native_events(native.read_bytes() if native.exists() else b"")
    pp_rows = {seq: (kind, value) for seq, kind, value in rows}
    for item in attempts:
        join(item, additions, lex, pp_rows, physical_rows, valid)
    counts = {
        "tentativas": len(attempts),
        "aceitos": sum(row["accepted"] for row in attempts),
        "rejeitados": sum(not row["accepted"] for row in attempts),
        "sinteticos": sum(row["synthetic"] for row in attempts),
        "vinculos_pp": sum(row["pp"] is not None for row in attempts),
        "vinculos_fisicos": sum(row["origin"] is not None for row in attempts),
        "desconhecidos": sum(row["accepted"] and row["origin"] is None for row in attempts),
    }
    published = {
        **context, "configuration_id": old.sha256(old.encode([context, index["revision"]])),
        "revision": index["revision"], "files": index["files"],
        "valid": valid, "parity": parity, "status": status,
        "runs": {mode: {"status": code, "channels": {name: old.channel(value) for name, value in data.items()},
                        **{name + "_diagnostic": data[name].decode(errors="backslashreplace")
                           for name in ("stdout", "stderr") if data[name]}}
                 for mode, (code, data) in runs.items()},
        "against_A": comparison, "same_BC_events": same_capture, "same_BC_origin_events": same_trace,
        "same_BC_identity_events_excluding_reuse": identity_events["B"] == identity_events["C"],
        "returns": {phase: {**old.channel(old.encode(entries)), "calls": len(entries),
                            "null": entries.count(None)} for phase, entries in c["returns"].items()},
        "keyword_coverage": coverage, "origin_error": origin_error,
        "counts": counts, "unknown_reasons": dict(Counter(row["reason"] for row in attempts if row["reason"])),
        "function_adds": list(additions.values()), "registrations": attempts,
    }
    published["registration_sha256"] = registration_digest(published)
    return published, (rows, index["records"], lex, a_channels)


def cases(folder, build_info):
    for label, unit, cwd, options in (
        ("original", ALERT, ROOT, ["-iinclude"]),
        ("clp-undoc", ALERT, ROOT, ["-iinclude", "-dHB_CLP_UNDOC"]),
        ("sem-clp-undoc", ALERT, ROOT, ["-iinclude", "-undef:HB_CLP_UNDOC"]),
        ("original", old.REAL, ROOT, ["-iinclude"]),
        ("direto", "direct.prg", SOURCE, []),
        ("traduzido", "translated.prg", SOURCE, []),
        ("duplicado", "duplicate.prg", SOURCE, []),
        ("opcao", "option.prg", SOURCE, ["-dDECLNAME=FromOption"]),
        ("implicito", "implicit.prg", SOURCE, ["-n-"]),
        ("promovido", "implicit.prg", SOURCE, ["-n2"]),
    ):
        yield case(folder, unit, cwd, label, options, build_info)
    for profile, name, line, column, original, replacement in (
        ("edita-prg", "translated.prg", 3, 6, "ArgName", "NewName"),
        ("edita-ch", "names.ch", 2, 39, "LitName", "AltName"),
    ):
        cwd = folder / profile
        cwd.mkdir()
        for file in ("translated.prg", "names.ch"):
            shutil.copyfile(SOURCE / file, cwd / file)
        path = cwd / name
        start, end = interval(path, line, column, original)
        original_bytes = path.read_bytes()
        path.write_bytes(original_bytes[:start] + replacement.encode() + original_bytes[end:])
        yield case(folder, "translated.prg", cwd, profile, [], build_info)


def main(args):
    assert args in ([], ["--record"])
    assert old.git("diff", "--name-only", old.UPSTREAM, "--", "src", "include", "config") == ""
    assert old.git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config") == ""
    assert (ROOT / "SPIKE-MAIN.md").read_bytes() == (LAB / "SPEC.md").read_bytes()
    before = old.prior.prior.snapshot()
    observations = []
    try:
        for label in ("one", "two"):
            folder = AREA / label
            folder.mkdir()
            build_info = build(old, LAB, folder)
            captured = list(cases(folder, build_info))
            try:
                proofs = evaluate(captured, folder, old)
            except AssertionError:
                # Preserve the actual channels and statuses in the invocation log.
                for observed, _ in captured:
                    print(json.dumps({key: observed[key] for key in (
                        "unit", "profile", "valid", "parity", "runs", "same_BC_events",
                        "origin_error", "oracle") if key in observed}, ensure_ascii=False),
                          file=sys.stderr)
                raise
            observations.append({"schema": 1, "build": build_info, "proofs": proofs,
                                 "cases": [published for published, _ in captured]})
    finally:
        assert old.prior.prior.snapshot() == before, "mudança no checkout, índice ou ignorados"

    one, two = map(old.encode, observations)
    repeat = {"runs": 2, "identical": one == two, "sha256": [old.sha256(one), old.sha256(two)],
              "ignored_files_checked": len(before[1])}
    assert repeat["identical"], repeat
    for name, data in (("observations.json", observations[0]), ("repeat.json", repeat)):
        path = LAB / "results" / name
        content = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
        if args == ["--record"]:
            path.write_bytes(content)
        else:
            assert path.read_bytes() == content, f"resultado publicado diverge em {name}"
    print("Duas reproduções idênticas. Inventário conferido.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[3:]))
