"""Collect the official channels, native returns and declaration observations."""
import importlib.util
import json
from pathlib import Path
import shutil
import sys

from link import build
from provenance import Trace, classification, fragments

LAB = Path(__file__).resolve().parent
ROOT, AREA = map(Path, sys.argv[1:3])
PREVIOUS = LAB.parent / "07-declarations"
sys.path.insert(0, str(PREVIOUS))
spec = importlib.util.spec_from_file_location("up07_measure", PREVIOUS / "measure.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
old = previous.old
from collect import Sources
from evaluate import interval

FIXTURES = LAB / "fixtures"
NESTED = LAB.parent / "02-pp-origin/fixtures"


def capture(folder, unit, cwd, profile, options, info, saved=None):
    base, previous_capture = saved or previous.case(folder, unit, cwd, profile, options, info)
    directory = folder / (Path(unit).stem + "-" + profile)
    paths = {key: directory / f"composite.{key}" for key in ("native", "returns", "origins")}
    status, channels = old.public(cwd, folder / "composite", unit, options, directory / "output",
                                  UP06_EVENTS=str(paths["returns"]), UP03_EVENTS=str(paths["origins"]),
                                  UP07_EVENTS=str(paths["native"]))
    paths_b = {key: directory / f"C.{key}" for key in paths}  # C of Upstream 07 is B here.
    reference = previous_capture[-1]
    public = {"status": status == base["runs"]["A"]["status"],
              **{key: value == reference[key] for key, value in channels.items()}}
    original_flows = {key: path.read_bytes() for key, path in paths_b.items()}
    composite = {key: path.read_bytes() for key, path in paths.items()}
    same = {key: original_flows[key] == composite[key] for key in ("returns", "native")}
    assert base["parity"] and all(public.values()) and all(same.values()), (
        unit, profile, public, same, status, channels["stderr"])
    sources = Sources(cwd, cwd)
    for path, meta in base["files"].items():
        sources.read(path)
        assert meta == sources.files[path]
    rows = previous_capture[0]
    trace = Trace(composite["origins"], len(rows), sources)
    legacy_trace = Trace(original_flows["origins"], len(rows), sources)
    assert sources.files == base["files"]
    records = []
    for row in base["registrations"]:
        old_pp = row["pp"]
        item = {key: row[key] for key in (
            "id", "type", "accepted", "synthetic", "site", "candidate_name",
            "registered_name", "function_scope", "symbol_scope")}
        item.update(previous_reason=row["reason"], pp=None, identity=None)
        if old_pp:
            seq = old_pp["sequence"]
            token = trace.outputs[seq]
            value = old_pp["value"].encode()
            parts = fragments(trace.slice([token]), token, value)
            item.update(pp={key: val for key, val in old_pp.items() if key != "identity"},
                        identity=token, classification=classification(parts))
            if row["origin"]:
                part, = parts
                assert part["value"] == row["origin"]["physical_name"]
                assert all(part["origin"][key] == row["origin"][key]
                           for key in ("path", "range", "sha256"))
            item["previous_identity"] = old_pp["identity"] if profile in ("minimo", "fronteira") else {
                "output": old_pp["identity"]["output"]}
        else:
            item["classification"] = "sintetica" if row["synthetic"] else "desconhecida"
        records.append(item)
    graphs = trace.slice(row["identity"] for row in records)
    event_volume = {}
    for mode, flows, identity_trace in (("B", original_flows, legacy_trace), ("C", composite, trace)):
        # Reuse is an allocator diagnostic and can vary with address layout.
        stable = {key: raw for key, raw in flows.items()}
        stable["origins"] = b"".join(line for line in stable["origins"].splitlines(keepends=True)
                                     if not line.startswith(b"reuse\t"))
        event_volume[mode] = {key: {**old.channel(raw), "events": len(raw.splitlines())}
                              for key, raw in stable.items()}
        event_volume[mode]["joins"] = identity_trace.joins
        event_volume[mode]["rewrites"] = identity_trace.events["rewrite"]
    if not trace.joins:
        assert event_volume["B"] == event_volume["C"]
    event_volume["C"]["rewrites_outside_join"] = trace.events["rewrite"] - trace.joins
    result = {
        **{key: base[key] for key in ("unit", "profile", "options", "revision",
                                      "files", "valid", "status", "returns", "queries")},
        "runs": {"A": base["runs"]["A"], "B": base["runs"]["C"],
                 "C": {"status": status, "channels": {key: old.channel(value)
                                                     for key, value in channels.items()}}},
        "parity": True, "C_against_A": public, "B_equals_C": same,
        "event_volume_without_reuse_markers": event_volume,
        "nodes": graphs, "registrations": records,
    }
    if unit == old.REAL:
        result["official_excerpt"] = {
            "pp_function": [line.decode().strip() for line in channels["ppo"].splitlines()
                            if b"FUNCTION HBGetList_ReadModal" in line],
            "c_registration": [line.decode().strip() for line in channels["c"].splitlines()
                               if b"HB_FUNC_STATIC( HBGETLIST_READMODAL )" in line],
            "gui_reader_in_C": b"HB_FUNC_STATIC( HBGETLIST_GUIREADER )" in channels["c"],
        }
        assert trace.reuse and legacy_trace.reuse
        result["allocator_reuse_observed"] = True
        pragma = [
            {"identity": token, "origin": origin, "end_event": trace.lifecycles.get(token)}
            for token, node in trace.nodes.items()
            if (origin := node.get("origin")) and origin["path"] == "include/hbclass.ch"
            and origin["range"] == interval(ROOT / "include/hbclass.ch", 118, 5, "__pragma")
        ]
        erased, = pragma
        assert erased["end_event"] == "rewrite"
        assert all(erased["identity"] not in (identifier for identifier, _ in node["operands"])
                   for node in trace.nodes.values() if node["kind"] == "join")
        result["unrelated_rewrite"] = erased
    return result, (trace, legacy_trace, rows, channels, original_flows["origins"], composite["origins"])


def edited(folder, profile, unit, edit):
    cwd = folder / ("inputs-" + profile)
    cwd.mkdir()
    for name in (unit, "join.ch"):
        shutil.copyfile(FIXTURES / name, cwd / name)
    name, line, col, before, after = edit
    path = cwd / name
    start, end = interval(path, line, col, before)
    raw = path.read_bytes()
    path.write_bytes(raw[:start] + after.encode() + raw[end:])
    return cwd


def basic(folder, info, minimum_only):
    cases = [
        ("ab-c.prg", "minimo", [], None),
        ("a-bc.prg", "fronteira", [], None),
        ("ab-c.prg", "esquerda", [], ("ab-c.prg", 2, 16, "Ab", "Xb")),
        ("ab-c.prg", "direita", [], ("ab-c.prg", 2, 20, "C", "D")),
    ]
    if not minimum_only:
        cases += [
            ("three.prg", "separador", [], None),
            ("three.prg", "esquerda", [], ("three.prg", 2, 15, "A_b", "Z_b")),
            ("three.prg", "direita", [], ("three.prg", 2, 20, "C_d", "E_d")),
            ("three.prg", "literal", [], ("join.ch", 2, 35, "_", "X")),
            ("repeat.prg", "repetido", [], None),
            ("copy.prg", "copia-posterior", [], None),
            ("option.prg", "raiz-opcao", ["-dFRAGMENT=Tail"], None),
            ("direct.prg", "controle", [], None),
        ]
    for unit, profile, options, edit in cases:
        cwd = edited(folder, Path(unit).stem + "-" + profile, unit, edit) if edit else FIXTURES
        yield cwd, capture(folder, unit, cwd, profile, options, info)


def collect(folder, minimum_only):
    from oracle import verify_basic, verify_legacy, verify_nested, verify_queries, verify_real
    info = build(previous, LAB, folder)
    samples = list(basic(folder, info, minimum_only))
    proofs = verify_basic(samples)
    cases = [case for _, (case, _) in samples]
    if not minimum_only:
        nested, data = capture(folder, "nested.prg", NESTED, "nested", [], info)
        proofs["nested"] = verify_nested(nested, data, NESTED)
        cases.append(nested)
        legacy = list(previous.cases(folder, info))
        proofs["regressions"] = previous.evaluate(legacy, folder, old)
        for saved in legacy:
            case = saved[0]
            unit, profile = case["unit"], case["profile"]
            cwd = ROOT if case["working_directory"] == "checkout" else PREVIOUS / "fixtures"
            if profile in ("edita-prg", "edita-ch"):
                cwd = folder / profile
            result, _ = capture(folder, unit, cwd, profile, case["options"][5:-1], info, saved)
            cases.append(result)
        proofs["regressions"]["against_published_07"] = verify_legacy(legacy, PREVIOUS)
        alternate, _ = capture(folder, old.REAL, ROOT, "sem-c53", ["-iinclude", "-undef:HB_COMPAT_C53"], info)
        cases.append(alternate)
        proofs["tgetlist"] = verify_real(cases, ROOT, old.REAL)
    from composite import digest
    for case in cases:
        case["integrity"] = digest(case)
    data = {"schema": 1, "build": info, "proofs": proofs, "cases": cases}
    if not minimum_only:
        proofs["queries"] = verify_queries(data)
    return data


def real_table(data):
    rows = ["perfil\tid\tsequencia_pp\tvalor_pp\tnome_registrado\tclassificacao"
            "\tid_07_no_retorno\tjuncoes_c\tfragmentos_fisicos"]
    for case in data["cases"]:
        if case["unit"] != old.REAL:
            continue
        for row in case["registrations"]:
            pp = row["pp"]
            fields = [case["profile"], row["id"], pp["sequence"] if pp else "",
                      pp["value"] if pp else "", row["registered_name"], row["classification"],
                      row["previous_identity"]["output"] if pp else ""]
            parts = fragments(case["nodes"], row["identity"], pp["value"].encode()) if pp else []
            fields.append(",".join(str(node) for node in sorted({
                node for part in parts for node, operand in part["chain"] if operand is not None})))
            fields.append("; ".join(
                f'{part["value"]} {part["origin"]["path"]}:{part["origin"]["range"]}'
                if part["origin"] else f'{part["value"]} ?' for part in parts) or "-")
            rows.append("\t".join(map(str, fields)))
    return ("\n".join(rows) + "\n").encode()


def main():
    args = sys.argv[3:]
    assert args in ([], ["--record"], ["--minimum"])
    assert old.git("diff", "--name-only", old.UPSTREAM, "--", "src", "include", "config", "Makefile") == ""
    assert old.git("ls-files", "--others", "--exclude-standard", "--", "src", "include", "config") == ""
    assert (ROOT / "SPIKE-MAIN.md").read_bytes() == (LAB / "SPEC.md").read_bytes()
    before = old.prior.prior.snapshot()
    outputs = []
    try:
        for name in ("one", "two"):
            folder = AREA / name
            folder.mkdir()
            outputs.append(collect(folder, args == ["--minimum"]))
            if args == ["--minimum"]:
                print(json.dumps(outputs[0]["proofs"], ensure_ascii=False, indent=2))
                return
    finally:
        assert old.prior.prior.snapshot() == before, "mudança no checkout, índice ou ignorados"
    a, b = map(old.encode, outputs)
    repeat = {"runs": 2, "identical": a == b, "sha256": [old.sha256(a), old.sha256(b)],
              "ignored_files_checked": len(before[1])}
    assert a == b, repeat
    for name, content in (("observations.json", a), ("repeat.json", old.encode(repeat)),
                          ("tgetlist.tsv", real_table(outputs[0]))):
        path = LAB / "results" / name
        if args == ["--record"]:
            path.write_bytes(content)
        else:
            assert path.read_bytes() == content, path.name
    print("Duas reproduções idênticas. Inventário conferido.")


if __name__ == "__main__":
    main()
