"""Observe os fluxos oficiais e preserve os elos nativos por unidade."""
from collections import Counter
from pathlib import Path
import shutil
import sys

LAB = Path(__file__).resolve().parent
UP11 = LAB.parent / "11-static-bindings"
sys.path.insert(0, str(UP11))
import collect11 as previous
from collect11 import old, prior, parser_tables, token_codes, Sources, Trace, fragments, classification


def build(folder):
    info, baseline = previous.build(folder)
    changed = folder / "capture"
    changed.mkdir()
    for name in ("harbour.y", "hbmain.c", "hbexprb.c", "bindings.inc", "exproptb.c"):
        local = changed / name
        shutil.copyfile(folder / "static" / name, local)
        patch = LAB / (name + ".patch")
        if patch.is_file():
            old.patch(local, patch, changed)
    pp = changed / "ppcore.c"
    shutil.copyfile(folder / "ppcore.c", pp)
    old.patch(pp, LAB / "ppcore.c.patch", changed)
    pp_flags = info["composite"]["flags"]
    pp_includes = [old.ROOT / "include", old.UP03, old.LAB, prior.UP08, LAB]
    old.run(["gcc", *pp_flags, *(f"-I{path}" for path in pp_includes),
             "-c", pp.name, "-o", "ppcore.o"], changed)
    old.run(["bison", "-d", "-o", "harboury.c", "harbour.y"], changed)
    assert parser_tables(changed / "harboury.c") == parser_tables(folder / "static/harboury.c")
    codes = token_codes(changed / "harboury.h")
    assert codes == token_codes(folder / "static/harboury.h")
    flags = [*old.FLAGS, "-include", "bindings.h"]
    includes = [old.ROOT / "include", prior.UP07, previous.UP09, UP11, LAB]
    objects = []
    for name in ("harboury", "hbmain", "exproptb"):
        obj = changed / (name + ".o")
        old.run(["gcc", *flags, *(f"-I{path}" for path in includes), "-c", name + ".c", "-o", obj], changed)
        objects.append(obj)
    for name in ("composite", "D"):
        (changed / name).symlink_to(folder / name)
    providers = {symbol: provider.replace("/static/", "/capture/")
                 for symbol, provider in info["up11"]["providers"].items()}
    providers["up12_start"] = "/capture/hbmain.o"
    switches = ",".join(f"--trace-symbol={symbol}" for symbol in providers)
    binary = changed / "with-bindings"
    report = old.run(["gcc", old.MAIN, changed / "ppcore.o", folder / "observed/complex.o", *objects,
                      folder / "binding/hbcomp.o", f"-L{old.LIB}",
                      *(f"-l{name}" for name in info["up11"]["libraries"]),
                      f"-Wl,-Map,link.map,{switches}", "-o", binary], changed)
    for symbol, provider in providers.items():
        definitions = [line for line in report.stderr.decode().splitlines()
                       if line.endswith(f": definition of {symbol}")]
        assert len(definitions) == 1 and f"{provider}: definition" in definitions[0], definitions
    mapping = (changed / "link.map").read_text()
    excludes = info["up11"]["excluded"]
    assert all(member not in mapping for member in excludes)
    assert "libhbcplr.a(ppcomp.o)" in mapping
    info["up12"] = {
        "providers": providers, "excluded": excludes, "flags": flags,
        "includes": [path.name for path in includes],
        "pp_flags": pp_flags, "pp_includes": [path.name for path in pp_includes],
        "pp_object": old.channel((changed / "ppcore.o").read_bytes()),
        "parser_tables_and_token_codes_equal_to_B": True,
        "binary": old.channel(binary.read_bytes()),
        "inputs_sha256": {path.name: old.digest(path) for path in
                          [*sorted(LAB.glob("*.patch")), LAB / "captures.h", LAB / "captures.inc", LAB / "delimiter.inc"]},
        "generated_parser": {name: old.digest(changed / name) for name in ("harboury.c", "harboury.h")},
        "runtime_tools": {name: old.digest(old.BIN.with_name(name)) for name in ("harbour", "hbmk2")},
    }
    return info, baseline, changed, int(codes["CBSTART"])


FIELDS = {
    "block": "id sequence",
    "frame": "id block parent function pass",
    "parameter": "id block sequence",
    "instance": "id parameter frame slot",
    "capture": "id frame declaration slot",
    "resolve": "expression frame function selected_function selected_frame local instance static capture holder original_slot slot scope inserted pass errors operation",
    "disposition": "frame disposition pass parameters captures",
    "table": "frame capture slot",
}


def decode(raw):
    active = {key: set() for key in ("block", "frame", "parameter", "instance", "capture")}
    result = {key: [] for key in FIELDS}
    for number, line in enumerate(raw.decode("ascii").splitlines(), 1):
        kind, *values = line.split("\t")
        if kind.startswith("end-"):
            target = kind[4:]
            ident = int(values[0])
            active[target].remove(ident)
            result[target][ident - 1]["end_event"] = number
            continue
        fields = FIELDS[kind].split()
        row = {key: value if key in ("operation", "disposition") else int(value)
               for key, value in zip(fields, values, strict=True)}
        row["event"] = number
        if kind in active:
            assert row["id"] == len(result[kind]) + 1
            active[kind].add(row["id"])
        refs = {"frame": "frame", "parent": "frame", "holder": "frame", "selected_frame": "frame",
                "block": "block", "parameter": "parameter", "instance": "instance", "capture": "capture"}
        for key, target in refs.items():
            assert not row.get(key) or row[key] in active[target], (kind, key, row)
        result[kind].append(row)
    assert not any(active.values()), active
    return result


def physical_sites(directory, cwd, case, events, cbstart, braces):
    """Recover the PP origin for the opening delimiter and parameter tokens."""
    decoded = old.parse_events((directory / "C.returns").read_bytes())
    sources = Sources(cwd, cwd)
    sources.read(case["unit"])
    for phase, path in decoded["opened"]:
        if phase == "unit":
            sources.read(path)
    rows = old.rows_from(decoded)
    pp = {seq: (kind, value) for seq, kind, value in rows}
    trace = Trace((directory / "C.origins").read_bytes(), len(rows), sources)
    _, _, lex = prior.previous.native_events((directory / "C.native").read_bytes())
    for kind in ("block", "parameter"):
        for row in events[kind]:
            seq = row["sequence"]
            view = lex.get(seq, {})
            token_kind, value = pp.get(seq, (None, b""))
            origin = {"sequence": seq, "classification": "desconhecida", "fragments": []}
            if (kind == "block" and view.get("lexer_token") == cbstart and value == b"{" or
                    kind == "parameter" and view.get("lexer_name") and token_kind == previous.KEYWORD):
                identity = trace.outputs[seq]
                nodes = trace.slice([identity])
                parts = fragments(nodes, identity, value)
                if kind == "block" and not identity and seq in braces:
                    brace, recorded_path, start = braces[seq]
                    path, contents = sources.read(recorded_path)
                    assert path in case["files"] and case["files"][path] == sources.files[path]
                    assert contents[start:start + 1] == value
                    identity = f"brace:{brace}"
                    parts = [{"pp_range": [0, 1], "value": "{", "root": identity, "chain": [], "reason": None,
                              "origin": {"path": path, "range": [start, start + 1],
                                         "sha256": sources.files[path]["sha256"], "hex": "7b"}}]
                for part in parts:
                    if physical := part["origin"]:
                        raw = sources.content[physical["path"]]
                        start = physical["range"][0]
                        physical["line"] = raw.count(b"\n", 0, start) + 1
                origin.update(identity=identity, pp_hex=value.hex(), **view,
                              classification=classification(parts), fragments=parts)
                case["provenance_nodes"].update(nodes)
            row["origin"] = origin


def collect(baseline, changed, cbstart, cwd, unit, profile, options=()):
    cases, streams = [], []
    for variant in (baseline, changed):
        directory = variant / f"{Path(unit).stem}-{profile}"
        extra, capture, brace_log = (variant / (directory.name + "." + name)
                                     for name in ("static", "capture", "braces"))
        old.ENV.update(UP11_EVENTS=str(extra), UP12_EVENTS=str(capture), UP12_BRACES=str(brace_log))
        try:
            case = prior.collect(variant, cwd, unit, profile, options)
        finally:
            del old.ENV["UP11_EVENTS"], old.ENV["UP12_EVENTS"], old.ENV["UP12_BRACES"]
        statics, selections, references, consumptions = previous.extra_events(extra.read_bytes() if extra.exists() else b"")
        previous.static_origins(directory, cwd, case, statics)
        previous.apply_evidence(case, statics, selections, references, consumptions)
        streams.append({name: (directory / f"C.{name}").read_bytes()
                        for name in ("returns", "native", "origins", "variables")} |
                       {"static": extra.read_bytes() if extra.exists() else b""})
        cases.append(case)
    b, c = cases
    flow = {key: streams[0][key] == streams[1][key] for key in streams[0] if key != "origins"}
    flow["origins_without_allocator_reuse"] = b["flow_hashes"]["origins"] == c["flow_hashes"]["origins"]
    a_b_c = {mode: case["parity"]["C"] for mode, case in zip(("B", "C"), cases, strict=True)}
    assert b["runs"]["A"] == c["runs"]["A"]
    c.update(valid=c["valid"] and all(flow.values()), parity=a_b_c, B_equals_C=flow,
             runs={"A": b["runs"]["A"], "B": b["runs"]["C"], "C": c["runs"]["C"]})
    assert all(all(row.values()) for row in a_b_c.values()) and all(flow.values()), (unit, profile, a_b_c, flow)
    raw = capture.read_bytes() if capture.exists() else b""
    events = decode(raw)
    braces = {}
    if brace_log.exists():
        for line in brace_log.read_text().splitlines():
            sequence, brace, path, offset = line.split("\t")
            assert int(sequence) not in braces and int(offset) >= 0
            braces[int(sequence)] = int(brace), path, int(offset)
    physical_sites(directory, cwd, c, events, cbstart, braces)
    c["brace_deliveries"] = len(braces)
    c["native"] = events
    c["native_stream"] = old.channel(raw)
    c["native_counts"] = dict(Counter(line.partition(b"\t")[0].decode() for line in raw.splitlines()))
    return c
