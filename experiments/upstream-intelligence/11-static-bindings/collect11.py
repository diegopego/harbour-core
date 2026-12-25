"""Build and collect native deltas over the Upstream 09 observer."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import shutil
import sys

LAB = Path(__file__).resolve().parent
UP09 = LAB.parent / "09-local-bindings"
sys.path.insert(0, str(UP09))

import experiment as prior
from build import parser_tables, token_codes
from collect import KEYWORD, Sources
from provenance import Trace, classification, fragments

old = prior.old


def build(folder):
    info = prior.build(folder)
    changed = folder / "static"
    changed.mkdir()
    inherited = folder / "binding"
    patches = ("harbour.y", "hbmain.c", "hbexprb.c", "bindings.inc")
    for name in (*patches, "exproptb.c"):
        source = UP09 if name == "bindings.inc" else inherited
        shutil.copyfile(source / name, changed / name)
        if name in patches:
            old.patch(changed / name, LAB / (name + ".patch"), changed)
    old.run(["bison", "-d", "-o", "harboury.c", "harbour.y"], changed)
    assert parser_tables(changed / "harboury.c") == parser_tables(inherited / "harboury.c")
    assert token_codes(changed / "harboury.h") == token_codes(inherited / "harboury.h")

    flags = [*old.FLAGS, "-include", "bindings.h"]
    includes = [old.ROOT / "include", prior.UP07, UP09, LAB]
    for name in ("harboury", "hbmain", "exproptb"):
        old.run(["gcc", *flags, *(f"-I{path}" for path in includes), "-c",
                 name + ".c", "-o", name + ".o"], changed)

    c = folder / "variant-c"
    c.mkdir()
    for name in ("composite", "D"):
        (c / name).symlink_to(folder / name)
    providers = {**info["bindings"]["providers"], "up11_consume": "/static/hbmain.o"}
    excludes = info["bindings"]["excluded"]
    switches = ",".join(f"--trace-symbol={symbol}" for symbol in providers)
    libraries = [*old.ARCHIVES, "m", "rt"]
    binary = c / "with-bindings"
    result = old.run(["gcc", old.MAIN, folder / "ppcore.o", folder / "observed/complex.o",
                      changed / "harboury.o", changed / "hbmain.o", inherited / "hbcomp.o",
                      changed / "exproptb.o", f"-L{old.LIB}", *(f"-l{name}" for name in libraries),
                      f"-Wl,-Map,link.map,{switches}", "-o", binary], changed)
    for symbol, provider in providers.items():
        definitions = [line for line in result.stderr.decode().splitlines()
                       if line.endswith(f": definition of {symbol}")]
        assert len(definitions) == 1 and f"{provider}: definition" in definitions[0], definitions
    mapping = (changed / "link.map").read_text()
    assert all(member not in mapping for member in excludes)
    assert "libhbcplr.a(ppcomp.o)" in mapping
    info["up11"] = {
        "providers": providers, "excluded": excludes, "flags": flags,
        "includes": ["include", "07-declarations", "09-local-bindings", "11-static-bindings"],
        "libraries": libraries, "parser_tables_and_tokens_equal_to_09": True,
        "binary": old.channel(binary.read_bytes()),
        "inputs_sha256": {path.name: old.digest(path) for path in
                          [*sorted(LAB.glob("*.patch")), LAB / "observer.h", LAB / "observer.inc"]},
        "generated_parser": {name: old.digest(changed / name) for name in ("harboury.c", "harboury.h")},
    }
    return info, c


def extra_events(raw):
    active, statics, selections, references, consumptions = {}, {}, [], {}, []
    for number, line in enumerate(raw.decode("ascii").splitlines(), 1):
        kind, *fields = line.split("\t")
        if kind == "static":
            ident, sequence, owner, module, scope, position, base, errors = map(int, fields)
            assert ident == len(statics) + 1
            active[ident] = statics[ident] = dict(
                id=f"S{ident}", inserted=True, category="STATIC", declaration_scope=scope,
                sequence=sequence, function=owner or None, owner_kind="module" if module else "function",
                position=position, base=base, insertion_event=number, errors_at_insertion=errors)
        elif kind == "retire":
            ident, = map(int, fields)
            active.pop(ident)["retirement_event"] = number
        elif kind == "select":
            ident, expr, initialization, function, synthetic, slot, scope = map(int, fields[:-1])
            assert ident in active and bool(expr) != bool(initialization)
            selections.append(dict(id=number, target=active[ident]["id"], expression=expr or None,
                                   initializer_sequence=initialization or None, function=function or None,
                                   synthetic_initialization=bool(synthetic), slot=slot, scope=scope,
                                   access=fields[-1]))
        elif kind == "reference":
            receipt, expr, function, opcode, offset = map(int, fields)
            assert receipt == len(references) + 1
            references[receipt] = dict(id=number, receipt=receipt, expression=expr,
                                       function=function, opcode=opcode, offset=offset)
        elif kind == "consume":
            receipt, expr, function, opcode, offset = map(int, fields)
            reference = references[receipt]
            assert reference["expression"] == expr and reference["function"] == function
            assert reference["offset"] + 3 <= offset and opcode == 135
            consumptions.append(dict(id=number, receipt=receipt, expression=expr, function=function,
                                     opcode=opcode, offset=offset))
        else:
            raise ValueError(kind)
    assert not active, active
    return list(statics.values()), selections, references, consumptions


def static_origins(directory, cwd, case, declarations):
    alert = case["unit"] == "src/rtl/alert.prg"
    if not declarations and not alert:
        return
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
    if alert:
        active_lines = set()
        for seq, (_, value) in pp.items():
            root = trace.outputs[seq]
            if not root or not value:
                continue
            for part in fragments(trace.slice([root]), root, value):
                if (origin := part["origin"]) and origin["path"] == case["unit"]:
                    active_lines.add(sources.content[origin["path"]].count(b"\n", 0, origin["range"][0]) + 1)
        case["pp_primary_lines"] = sorted(active_lines)
    for item in declarations:
        seq = item["sequence"]
        token = lex.get(seq)
        if not token or not token["lexer_name"] or pp.get(seq, (None,))[0] != KEYWORD:
            item["origin"] = {"sequence": seq, "classification": "desconhecida", "fragments": []}
            continue
        root, value = trace.outputs[seq], pp[seq][1]
        nodes = trace.slice([root])
        parts = fragments(nodes, root, value)
        for part in parts:
            if origin := part["origin"]:
                origin["line"] = sources.content[origin["path"]].count(b"\n", 0, origin["range"][0]) + 1
        item["origin"] = {"sequence": seq, "identity": root, "pp_hex": value.hex(), **token,
                          "classification": classification(parts), "fragments": parts}
        case["provenance_nodes"].update(nodes)


def apply_evidence(case, declarations, selections, references, consumptions):
    functions = {row["id"] for row in case["functions"] if row["accepted"] and not row["synthetic"]}
    helpers = [row["id"] for row in case["functions"] if row["accepted"] and row["synthetic"]
               and row["site"] == "init-helper"]
    for row in declarations:
        row["eligible"] = (case["valid"] and row["errors_at_insertion"] == 0
                           and "identity" in row["origin"]
                           and (row["owner_kind"] == "module" or row["function"] in functions))

    uses = {row["id"]: row for row in case["uses"]}
    static_index = {row["id"]: row for row in declarations}
    for item in selections:
        if item["expression"] in uses:
            uses[item["expression"]].setdefault("static_evidence", []).append(item)
        if item["initializer_sequence"]:
            declaration = static_index[item["target"]]
            # The target comes from the native result. The PP sequence ties the
            # generated assignment to the declaration action that created it.
            tied = (item["initializer_sequence"] == declaration["sequence"]
                    and item["synthetic_initialization"] and item["access"] == "write")
            declaration.setdefault("initialization", []).append(
                dict(item, tied=tied, synthetic_function=helpers[0] if len(helpers) == 1 else None))

    for row in uses.values():
        evidence = row.get("static_evidence", [])
        targets = {item["target"] for item in evidence}
        if len(targets) == 1:
            declaration = static_index[next(iter(targets))]
            scopes = {"module": 48, "function": 16}
            fields = ("function", "scope", "slot", "access")
            if (declaration["eligible"] and "identity" in row["origin"] and row["function"] in functions
                    and len(row["events"]) == len(evidence)
                    and all(item["scope"] == scopes[declaration["owner_kind"]]
                            and not item["synthetic_initialization"]
                            and item["function"] == row["function"]
                            and all(item[key] == resolution[key] for key in fields)
                            for item, resolution in zip(evidence, row["events"], strict=True))):
                row.update(declaration=declaration["id"], reason=None)

    for reference in references.values():
        if reference["expression"] in uses:
            uses[reference["expression"]].setdefault("reference_emission", []).append(reference)
    for event in consumptions:
        use = uses.get(event["expression"])
        if (case["valid"] and use and use["declaration"] is not None
                and use["function"] == event["function"]
                and len(use["events"]) == 1 and use["events"][0]["access"] == "reference"):
            use.update(access="RW", consumption=event)

    for write in uses.values():
        fold = write.get("fold")
        if not fold or fold["role"] != "W" or write["declaration"] not in static_index:
            continue
        read = uses[fold["other"]]
        if (read["fold"]["other"] != write["id"] or read["fold"]["event"] != fold["event"]
                or read["function"] != write["function"] or read["events"]
                or "identity" not in read["origin"]):
            continue
        read.update(declaration=write["declaration"], reason=None)
        proof = {"expression": write["id"], "fold": fold["event"],
                 "selections": [event["id"] for event in write["static_evidence"]]}
        if write["access"] == "RW":
            write["access"], read["access"] = "W", "R"
            if "consumption" in write:
                proof["consumption"] = write["consumption"]["id"]
        write["static_fold"], read["static_fold"] = proof, proof

    for row in uses.values():
        row["access_gap"] = ("referencia_sem_consumo_comprovado" if row["access"] == "?"
                             and any(event["access"] == "reference" for event in row["events"])
                             else "acesso_sem_prova" if row["access"] == "?" else None)
    case["declarations"].extend(declarations)


def same_old_records(b, c):
    """Match inherited expressions by PP delivery, independently of ordinal IDs."""
    old_uses = {row["sequence"]: row for row in b["uses"]}
    new_uses = {row["sequence"]: row for row in c["uses"]}
    old_ids, new_ids = ({row["id"]: row for row in case["uses"]} for case in (b, c))
    assert len(old_uses) == len(b["uses"]) and len(new_uses) == len(c["uses"])

    def projected(row, index):
        return {key: row[key] for key in ("sequence", "function", "origin", "end", "declaration",
                                          "access", "reason")} | {
            "events": [{key: value for key, value in event.items() if key != "id"}
                       for event in row["events"]],
            "fold": (row["fold"]["role"], index[row["fold"]["other"]]["sequence"]) if "fold" in row else None,
        }

    return (b["declarations"] == c["declarations"] and b["functions"] == c["functions"]
            and old_uses.keys() <= new_uses.keys()
            and all(projected(row, old_ids) == projected(new_uses[seq], new_ids)
                    for seq, row in old_uses.items()))


def collect(folder, variant, cwd, unit, profile, options=(), registry_only=False):
    b = prior.collect(folder, cwd, unit, profile, options, registry_only)
    directory = variant / f"{Path(unit).stem}-{profile}"
    extra = variant / f"{directory.name}.extra"
    old.ENV["UP11_EVENTS"] = str(extra)
    try:
        c = prior.collect(variant, cwd, unit, profile, options, registry_only)
    finally:
        del old.ENV["UP11_EVENTS"]

    delta = extra.read_bytes() if extra.exists() else b""
    statics, selected, references, consumed = extra_events(delta)
    def stream(name):
        return folder.joinpath(directory.name, f"C.{name}").read_bytes(), (directory / f"C.{name}").read_bytes()

    comparisons = {}
    for name in ("returns", "native"):
        before, after = stream(name)
        comparisons[name] = before == after
    comparisons["origins_without_allocator_reuse"] = len({
        b"".join(line for line in raw.splitlines(keepends=True) if not line.startswith(b"reuse\t"))
        for raw in stream("origins")}) == 1
    comparisons["inherited_records"] = same_old_records(b, c)
    parity = {mode: c["parity"]["C"] if mode == "C" else b["parity"]["C"] for mode in ("B", "C")}
    assert all(all(row.values()) for row in parity.values()), (unit, profile, parity)
    assert all(comparisons.values()), (unit, profile, comparisons)
    assert b["valid"] == c["valid"] == (unit != "invalid.prg"), (unit, profile, c["runs"])
    assert b["runs"]["A"] == c["runs"]["A"]
    if not registry_only:
        static_origins(directory, cwd, c, statics)
        if unit in ("src/rtl/alert.prg", "statics.prg", "oper.prg"):
            no_consumption = deepcopy(c)
            apply_evidence(no_consumption, deepcopy(statics), selected, references, [])
        apply_evidence(c, statics, selected, references, consumed)
        if unit in ("src/rtl/alert.prg", "statics.prg", "oper.prg"):
            assert [row["declaration"] for row in no_consumption["uses"]] == [
                row["declaration"] for row in c["uses"]]
            c["without_consumption"] = [
                {"sequence": row["sequence"], "declaration": row["declaration"],
                 "access": row["access"], "access_gap": row["access_gap"]}
                for row in no_consumption["uses"] if any(e["access"] == "reference" for e in row["events"])]
    c.update(parity=parity, B_equals_C=comparisons,
             runs={"A": b["runs"]["A"], "B": b["runs"]["C"], "C": c["runs"]["C"]},
             observer_events=dict(Counter(line.partition(b"\t")[0].decode() for line in delta.splitlines())),
             observer_stream=old.channel(delta))
    return b, c
