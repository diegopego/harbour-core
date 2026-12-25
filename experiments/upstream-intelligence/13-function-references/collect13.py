"""Reutiliza o build e os observadores do 12 e adiciona o fluxo de chamadas."""
from collections import defaultdict
from pathlib import Path
import shutil
import sys

LAB = Path(__file__).resolve().parent
UP12 = LAB.parent / "12-codeblock-captures"
sys.path.insert(0, str(UP12))

import collect12 as inherited
from collect12 import old, previous, prior, Sources, Trace, fragments, classification


def build(folder):
    info, _, baseline, cbstart = inherited.build(folder)
    changed = folder / "calls"
    changed.mkdir()
    for name in ("harbour.y", "hbmain.c", "hbexprb.c", "exproptb.c", "bindings.inc", "hbcomp.c"):
        source = folder / "binding" if name == "hbcomp.c" else baseline
        shutil.copyfile(source / name, changed / name)
        patch = LAB / (name + ".patch")
        if patch.is_file():
            old.patch(changed / name, patch, changed)
    old.run(["bison", "-d", "-o", "harboury.c", "harbour.y"], changed)
    assert inherited.parser_tables(changed / "harboury.c") == inherited.parser_tables(baseline / "harboury.c")
    assert inherited.token_codes(changed / "harboury.h") == inherited.token_codes(baseline / "harboury.h")
    flags = [*info["up12"]["flags"], "-include", "calls.h"]
    includes = [old.ROOT / "include", prior.UP07, previous.UP09, inherited.UP11, UP12, LAB]
    objects = []
    for name in ("harboury", "hbmain", "exproptb", "hbcomp"):
        obj = changed / (name + ".o")
        old.run(["gcc", *flags, *(f"-I{path}" for path in includes), "-c", name + ".c", "-o", obj], changed)
        objects.append(obj)
    for name in ("composite", "D"):
        (changed / name).symlink_to(folder / name)
    providers = {key: value.replace("/capture/", "/calls/")
                 for key, value in info["up12"]["providers"].items()}
    providers.update(hb_comp_new="/calls/hbcomp.o", up13_syntax="/calls/hbmain.o",
                     hb_compGenPushFunCall="/calls/hbmain.o", hb_compGenPushFunRef="/calls/hbmain.o",
                     hb_compGenPushFunSym="/calls/hbmain.o", hb_compGenPushSymbol="/calls/hbmain.o")
    switches = ",".join(f"--trace-symbol={symbol}" for symbol in providers)
    binary = changed / "with-bindings"
    linked = old.run(["gcc", old.MAIN, baseline / "ppcore.o", folder / "observed/complex.o",
                      *objects, f"-L{old.LIB}", *(f"-l{name}" for name in info["up11"]["libraries"]),
                      f"-Wl,-Map,link.map,{switches}", "-o", binary], changed)
    for symbol, provider in providers.items():
        definitions = [line for line in linked.stderr.decode().splitlines()
                       if line.endswith(f": definition of {symbol}")]
        assert len(definitions) == 1 and f"{provider}: definition" in definitions[0], definitions
    mapping = (changed / "link.map").read_text()
    assert all(member not in mapping for member in info["up12"]["excluded"])
    assert "libhbcplr.a(ppcomp.o)" in mapping
    info["up13"] = {
        "providers": providers, "excluded": info["up12"]["excluded"], "flags": flags,
        "include_order": [path.name for path in includes], "binary": old.channel(binary.read_bytes()),
        "parser_tables_and_tokens_equal_to_B": True,
        "reused_pp_object": old.channel((baseline / "ppcore.o").read_bytes()),
        "objects": {p.name: old.channel(p.read_bytes()) for p in objects},
        "inputs_sha256": {path.name: old.digest(path) for path in
                          [*sorted(LAB.glob("*.patch")), LAB / "calls.h", LAB / "calls.inc"]},
        "generated_parser": {name: old.digest(changed / name) for name in ("harboury.c", "harboury.h")},
    }
    return info, baseline, changed, cbstart


def provenance(directory, cwd, case):
    decoded = old.parse_events((directory / "C.returns").read_bytes())
    sources = Sources(cwd, cwd)
    for path in case["files"]:
        sources.read(path)
    assert case["files"] == sources.files
    rows = old.rows_from(decoded)
    pp = {seq: (kind, value) for seq, kind, value in rows}
    trace = Trace((directory / "C.origins").read_bytes(), len(rows), sources)
    _, _, lex = prior.previous.native_events((directory / "C.native").read_bytes())

    def position(sequence):
        view = lex.get(sequence, {})
        kind, value = pp.get(sequence, (None, b""))
        origin = {"sequence": sequence, "classification": "desconhecida", "fragments": []}
        if kind != previous.KEYWORD or not view.get("lexer_name"):
            return origin
        root = trace.outputs[sequence]
        parts = fragments(trace.slice([root]), root, value)
        for part in parts:
            if physical := part["origin"]:
                raw = sources.content[physical["path"]]
                start = physical["range"][0]
                physical["line"] = raw.count(b"\n", 0, start) + 1
                physical["column"] = start - raw.rfind(b"\n", 0, start)
        return {**origin, **view, "identity": root, "pp_hex": value.hex(),
                "classification": classification(parts), "fragments": parts}

    return position


FIELDS = {
    "syntax": "expression sequence owner frame expr_type initial_call",
    "reduced": "expression expr_type",
    "reference": "previous expression",
    "end-expression": "expression",
    "symbol": "symbol category name",
    "association": "symbol attempt scope site",
    "select": "expression symbol slot flags scope at_emission has_function owner frame sequence path",
    "operation": "expression frame operation opcode",
    "final": "symbol function has_function scope",
}


def decode(raw):
    trace = defaultdict(list)
    live_expr, live_symbols, seen_expr, seen_symbols = set(), set(), set(), set()
    for event, line in enumerate(raw.decode("ascii").splitlines(), 1):
        kind, *values = line.split("\t")
        row = {key: value if key in ("name", "site", "path", "operation") else int(value)
               for key, value in zip(FIELDS[kind].split(), values, strict=True)}
        expr, symbol = row.get("expression"), row.get("symbol")
        if kind in ("syntax", "reference"):
            assert expr not in seen_expr
            assert kind != "reference" or row["previous"] in live_expr
            live_expr.add(expr)
            seen_expr.add(expr)
        if kind == "symbol":
            assert symbol not in seen_symbols
            live_symbols.add(symbol)
            seen_symbols.add(symbol)
        assert (expr is None or expr in live_expr) and (symbol is None or symbol in live_symbols), row
        if kind == "end-expression":
            live_expr.remove(expr)
        if kind == "final":
            live_symbols.remove(symbol)
        trace[kind].append(dict(row, event=event))
    assert not live_expr and not live_symbols, (live_expr, live_symbols)
    return {kind: trace[kind] for kind in FIELDS}


def optional(path):
    return path.read_bytes() if path.is_file() else None


def collect_variant(variant, directory, cbstart, cwd, unit, profile, options):
    extra, capture, braces_path = (variant / (directory.name + "." + name)
                                  for name in ("static", "capture", "braces"))
    old.ENV.update(UP11_EVENTS=str(extra), UP12_EVENTS=str(capture), UP12_BRACES=str(braces_path))
    try:
        case = prior.collect(variant, cwd, unit, profile, options)
    finally:
        del old.ENV["UP11_EVENTS"], old.ENV["UP12_EVENTS"], old.ENV["UP12_BRACES"]
    statics, selections, references, consumptions = previous.extra_events(optional(extra) or b"")
    previous.static_origins(directory, cwd, case, statics)
    previous.apply_evidence(case, statics, selections, references, consumptions)
    raw = optional(capture) or b""
    events = inherited.decode(raw)
    braces = {}
    if braces_path.is_file():
        for line in braces_path.read_text().splitlines():
            sequence, brace, path, offset = line.split("\t")
            assert int(sequence) not in braces and int(offset) >= 0
            braces[int(sequence)] = int(brace), path, int(offset)
    inherited.physical_sites(directory, cwd, case, events, cbstart, braces)
    case["native"] = events
    case["native_stream"] = old.channel(raw)
    return case


def collect(baseline, changed, cbstart, cwd, unit, profile, options=()):
    directories = [binary / f"{Path(unit).stem}-{profile}" for binary in (baseline, changed)]
    trace_path = changed / (directories[1].name + ".calls")
    old.ENV["UP13_EVENTS"] = str(trace_path)
    try:
        b, c = [collect_variant(variant, directory, cbstart, cwd, unit, profile, options)
                for variant, directory in zip((baseline, changed), directories, strict=True)]
    finally:
        del old.ENV["UP13_EVENTS"]
    bdir, cdir = directories
    public = {}
    for suffix in ("stdout", "stderr", "ppo", "ppt", "c"):
        left, right = [d / "C" / ("captured." + suffix) for d in directories]
        public[suffix] = (left.is_file() == right.is_file() and
                          (not left.is_file() or left.read_bytes() == right.read_bytes()))
    public["status"] = b["runs"]["C"]["status"] == c["runs"]["C"]["status"]
    flow = {name: optional(bdir / f"C.{name}") == optional(cdir / f"C.{name}")
            for name in ("returns", "native", "variables")}
    for name in ("static", "capture", "braces"):
        paths = [directory.parent / (directory.name + "." + name) for directory in directories]
        flow[name] = (paths[0].exists() == paths[1].exists() and
                      (not paths[0].exists() or paths[0].read_bytes() == paths[1].read_bytes()))
    flow["origins_without_allocator_reuse"] = b["flow_hashes"]["origins"] == c["flow_hashes"]["origins"]
    assert b["runs"]["A"] == c["runs"]["A"]
    c["parity"] = {"A/B": b["parity"]["C"], "A/C": c["parity"]["C"], "B/C": public}
    c["runs"]["B"] = b["runs"]["C"]
    c["B_equals_C"] = flow
    c["valid"] = b["valid"] and c["valid"] and all(public.values()) and all(flow.values())
    raw = trace_path.read_bytes()
    trace = decode(raw)
    c["calls_stream"] = old.channel(raw)
    return c, trace, provenance(cdir, cwd, c)
