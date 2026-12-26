"""Construa e leia as variantes com as mesmas entradas do compilador oficial."""
from collections import defaultdict
from functools import cache
from pathlib import Path
import shutil
import sys

LAB = Path(__file__).resolve().parent
UP13 = LAB.parent / "13-function-references"
sys.path.insert(0, str(UP13))
import collect13 as prior
from collect13 import old


def build(folder):
    info, _, baseline, cbstart = prior.build(folder)
    changed = folder / "messages"
    changed.mkdir()
    sources = {name: baseline / name for name in
               ("harbour.y", "hbmain.c", "hbcomp.c", "exproptb.c", "hbexprb.c", "bindings.inc")}
    sources["ppcore.c"] = folder / "capture/ppcore.c"
    sources["expropta.c"] = old.ROOT / "src/compiler/expropta.c"
    sources["hbexpra.c"] = old.ROOT / "include/hbexpra.c"
    for name, source in sources.items():
        target = changed / name
        shutil.copyfile(source, target)
        patch = LAB / (name + ".patch")
        if patch.is_file():
            old.patch(target, patch, changed)
    old.run(["bison", "-d", "-o", "harboury.c", "harbour.y"], changed)
    assert prior.inherited.parser_tables(changed / "harboury.c") == prior.inherited.parser_tables(baseline / "harboury.c")
    assert prior.inherited.token_codes(changed / "harboury.h") == prior.inherited.token_codes(baseline / "harboury.h")
    flags = [*info["up13"]["flags"], "-include", "messages.h"]
    includes = [old.ROOT / "include", prior.prior.UP07, prior.previous.UP09, prior.inherited.UP11,
                prior.UP12, UP13, LAB]
    pp_flags = info["composite"]["flags"]
    pp_includes = [old.ROOT / "include", old.UP03, old.LAB, prior.prior.UP08, prior.UP12, LAB]
    objects = []
    for name in ("harboury", "hbmain", "hbcomp", "expropta", "exproptb", "ppcore"):
        switches, directories = (pp_flags, pp_includes) if name == "ppcore" else (flags, includes)
        old.run(["gcc", *switches, *(f"-I{path}" for path in directories),
                 "-c", name + ".c", "-o", name + ".o"], changed)
        objects.append(changed / (name + ".o"))
    for name in ("composite", "D"):
        (changed / name).symlink_to(folder / name)
    providers = {symbol: path.replace("/calls/", "/messages/").replace("/capture/", "/messages/")
                 for symbol, path in info["up13"]["providers"].items()}
    providers.update(up14_send="/messages/hbmain.o", hb_compGenMessage="/messages/hbmain.o",
                     hb_compGenMessageData="/messages/hbmain.o", hb_compExprNewFunCall="/messages/expropta.o")
    switches = ",".join(f"--trace-symbol={symbol}" for symbol in providers)
    binary = changed / "with-bindings"
    link = old.run(["gcc", old.MAIN, folder / "observed/complex.o", *objects,
                    f"-L{old.LIB}", *(f"-l{name}" for name in info["up11"]["libraries"]),
                    f"-Wl,-Map,link.map,{switches}", "-o", binary], changed)
    for symbol, provider in providers.items():
        definitions = [line for line in link.stderr.decode().splitlines()
                       if line.endswith(f": definition of {symbol}")]
        assert len(definitions) == 1 and f"{provider}: definition" in definitions[0], definitions
    mapping = (changed / "link.map").read_text()
    excluded = [*info["up13"]["excluded"], "libhbcplr.a(expropta.o)"]
    assert all(member not in mapping for member in excluded)
    assert "libhbcplr.a(ppcomp.o)" in mapping
    info["up14"] = dict(providers=providers, excluded=excluded, flags=flags, pp_flags=pp_flags,
                        include_order=[path.name for path in includes],
                        pp_include_order=[path.name for path in pp_includes],
                        parser_tables_and_tokens_equal=True, binary=old.channel(binary.read_bytes()),
                        objects={p.name: old.channel(p.read_bytes()) for p in objects},
                        inputs={p.name: old.digest(p) for p in sorted(LAB.glob("*"))
                                if p.suffix in {".patch", ".inc", ".h"}},
                        generated_parser={name: old.digest(changed / name)
                                          for name in ("harboury.c", "harboury.h")})
    return info, baseline, changed, cbstart


FIELDS = {
    "expression": "id type", "free": "id", "copy": "source target",
    "site": "expression first last", "send": "expression sequence source owner call normalized",
    "receiver": "expression receiver first last", "call-result": "expression call",
    "assignment": "binding value owner", "symbol": "id category name",
    "selection": "expression receiver binding receiver_call symbol setter opcode frame",
    "operation": "id expression frame role opcode code count",
    "argument": "operation index element expression call type value",
}
TEXT = {"source": {"send"}, "normalized": {"send"}, "name": {"symbol"},
        "opcode": {"selection", "operation"}, "role": {"operation"}, "value": {"argument"}}


def decode(raw):
    rows = defaultdict(list)
    living = set()
    for event, line in enumerate(raw.decode("ascii").splitlines(), 1):
        kind, *values = line.split("\t")
        row = {key: value if kind in TEXT.get(key, ()) else int(value)
               for key, value in zip(FIELDS[kind].split(), values, strict=True)}
        if kind == "expression":
            assert row["id"] == len(rows[kind]) + 1
            living.add(row["id"])
        if kind == "free":
            living.remove(row["id"])
        keys = {"copy": ("source", "target"), "assignment": ("value",)}
        for key in keys.get(kind, ("expression", "receiver")):
            assert not row.get(key) or row[key] in living, (kind, row)
        rows[kind].append(dict(row, event=event))
    assert not living, living
    return {key: rows[key] for key in FIELDS}


def positions(directory, cwd, case, sidecar):
    class Sources(prior.Sources):
        def read(self, name):
            path, data = super().read(name)
            if path is not None:
                return path, data
            actual = (cwd / name).resolve()
            include = old.ROOT / "include"
            if actual.is_relative_to(include) and actual.is_file():
                path = actual.relative_to(old.ROOT).as_posix()
                if path not in self.files:
                    data = actual.read_bytes()
                    blob = old.run(["git", "cat-file", "blob", f"{old.UPSTREAM}:{path}"], old.ROOT).stdout
                    assert blob == data
                    self.content[path] = data
                    self.files[path] = dict(bytes=len(data), sha256=old.sha256(data))
                return path, self.content[path]
            return None, None

    sources = Sources(cwd, cwd)
    sources.read(case["unit"])
    report = old.parse_events((directory / "C.returns").read_bytes())
    for phase, path in report["opened"]:
        if phase == "unit":
            sources.read(path)
    case["files"] = sources.files
    case["revision"] = old.sha256(old.encode(sorted(sources.files.items())))
    _, _, lex = prior.prior.previous.native_events((directory / "C.native").read_bytes())
    tokens = {seq: (kind, value) for seq, kind, value in
              old.rows_from(report)}
    trace = prior.Trace((directory / "C.origins").read_bytes(), len(tokens), sources)
    colons, strings = {}, {}
    for line in sidecar.decode().splitlines():
        kind, seq, *values = line.split("\t")
        seq = int(seq)
        if kind == "colon":
            file, offset = values
            path, raw = sources.read(file)
            offset = int(offset)
            if raw is None:
                continue
            assert raw[offset:offset+1] == b":" == tokens[seq][1]
            colons[seq] = dict(path=path, range=[offset, offset+1], sha256=sources.files[path]["sha256"], hex="3a")
        else:
            strings[seq] = int(values[0])

    def coords(physical):
        data = sources.content[physical["path"]]
        start = physical["range"][0]
        return dict(physical, line=data.count(b"\n", 0, start)+1,
                    column=start-data.rfind(b"\n", 0, start))

    @cache
    def position(seq):
        if seq in colons:
            part = dict(value=":", origin=coords(colons[seq]), chain=[], root=None, pp_range=[0, 1])
            return dict(sequence=seq, classification="simples", fragments=[part], pp_hex="3a")
        kind, value = tokens.get(seq, (None, b""))
        root = strings.get(seq) or trace.outputs.get(seq)
        if root and (kind == prior.previous.KEYWORD or seq in strings):
            nodes = trace.slice([root])
            parts = prior.fragments(nodes, root, value)
            expansion_sites = {expansion["id"]: expansion for node in nodes.values()
                               if (expansion := node.get("expansion")) and expansion["path"]}
            for row in parts:
                if row["origin"]:
                    row["origin"] = coords(row["origin"])
            return dict(sequence=seq, identity=root, pp_hex=value.hex(), fragments=parts,
                        classification=prior.classification(parts), stringified=seq in strings,
                        last_expansion=expansion_sites[max(expansion_sites)] if expansion_sites else None,
                        **lex.get(seq, {}))
        return dict(sequence=seq, classification="desconhecida", fragments=[], pp_hex=value.hex())

    return position


def collect(baseline, changed, cbstart, cwd, unit, profile, flags):
    cases, directories, calls = [], [], []
    for variant in (baseline, changed):
        directory = variant / f"{Path(unit).stem}-{profile}"
        stem = variant / directory.name
        log = stem.with_suffix(".calls")
        env = {"UP13_EVENTS": str(log)}
        if variant == changed:
            env.update(UP14_EVENTS=str(stem.with_suffix(".messages")), UP14_PP=str(stem.with_suffix(".ppsites")))
        old.ENV.update(env)
        try:
            case = prior.collect_variant(variant, directory, cbstart, cwd, unit, profile, flags)
        finally:
            for key in env:
                del old.ENV[key]
        cases.append(case)
        calls.append(prior.optional(log))
        directories.append(directory)
    b, c = cases
    bd, cd = directories
    public = {suffix: prior.optional(bd / "C" / ("captured." + suffix)) ==
              prior.optional(cd / "C" / ("captured." + suffix))
              for suffix in ("stdout", "stderr", "ppo", "ppt", "c")}
    public["status"] = b["runs"]["C"]["status"] == c["runs"]["C"]["status"]
    flow = {name: prior.optional(bd / f"C.{name}") == prior.optional(cd / f"C.{name}")
            for name in ("returns", "native", "variables")}
    for name in ("static", "capture", "braces"):
        flow[name] = prior.optional(baseline / (bd.name + "." + name)) == prior.optional(changed / (cd.name + "." + name))
    flow["calls"] = calls[0] == calls[1]
    flow["origins_without_allocator_reuse"] = b["flow_hashes"]["origins"] == c["flow_hashes"]["origins"]
    assert b["runs"]["A"] == c["runs"]["A"]
    c["parity"] = {"A/B": b["parity"]["C"], "A/C": c["parity"]["C"], "B/C": public}
    c["runs"] = {"A": c["runs"]["A"], "B": b["runs"]["C"], "C": c["runs"]["C"]}
    c["B_equals_C"] = flow
    c["valid"] = b["valid"] and c["valid"] and all(public.values()) and all(flow.values())
    c["calls_stream"] = old.channel(calls[1])
    stem = changed / cd.name
    msg = prior.optional(stem.with_suffix(".messages")) or b""
    pp = prior.optional(stem.with_suffix(".ppsites")) or b""
    c["message_stream"], c["pp_sites_stream"] = old.channel(msg), old.channel(pp)
    pos = positions(cd, cwd, c, pp)
    return c, decode(msg), prior.decode(calls[1] or b""), pos
