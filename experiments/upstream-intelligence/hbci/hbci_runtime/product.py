"""One actual hbmk2 link. Only for trusted, reviewed, stable local inputs."""
from contextlib import closing
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import subprocess
import tempfile

import bridge
from build import sha
from capture import ENV, fingerprint, run
import expression_origin
import hbmk
from live import digest, relation_digest
from time import perf_counter
import native
import project
from transport import require
from workspace import contained, discover, release

ORIGIN = "hbmk2_final_gnu_v1"


def definition(folder, name, caller, trace, mapping, symbols, inputs):
    suffix = ": definition of " + name
    hits = [line[:-len(suffix)].split(": ", 1)[-1] for line in trace if line.endswith(suffix)]
    if len(hits) != 1:
        return None
    provider, = hits
    claim = native.link_claim(name, caller, provider, trace, mapping, symbols)
    if not claim:
        return None
    match = re.fullmatch(r"(/[^()]+\.a)\(([A-Za-z0-9_.+-]+\.o)\)", provider)
    if match:
        archive, member = match.groups()
        path = Path(archive)
        with path.open("rb") as stream:
            if stream.read(8) != b"!<arch>\n":
                return None
        if run(["ar", "t", path], folder).stdout.decode().splitlines().count(member) != 1:
            return None
        obj = folder / ("member-" + name + ".o")
        obj.write_bytes(run(["ar", "p", path, member], folder).stdout)
        claim.update(archive=archive, member=member, archive_sha256=fingerprint(path)["sha256"])
    elif provider.endswith(".o") and Path(provider).is_absolute():
        obj = path = Path(provider)
    else:
        return None
    if "LOAD " + str(path) not in mapping:
        return None
    bridge.remember(inputs, [path, obj])
    entries = [s for s in native.elf(obj, folder, read_relocations=False)[0].values()
               if s["name"] == name and s["kind"] == "FUNC" and s["section"] == ".text"
               and s["bind"] == "GLOBAL" and s["size"] > 0]
    if len(entries) != 1:
        return None
    entry, = entries
    start, size, _ = claim["contribution"]
    if start + entry["value"] != claim["address"] or entry["value"] + entry["size"] > size:
        return None
    final = [s for s in symbols.values() if s["name"] == name]
    if len(final) != 1 or any(final[0][k] != entry[k] for k in ("bind", "kind", "size", "section")):
        return None
    return dict(claim, object=str(obj), object_sha256=fingerprint(obj)["sha256"], definition=entry)


def check_recipe(plan, trace, work):
    # Compare hbmk2's reported inputs and switches, never execute its trace.
    lines = [line for line in trace if line.startswith("(") and ") " in line]
    require(len(lines) == 1, "invocação Harbour ambígua")
    args = shlex.split(lines[0].split(") ", 1)[1])
    require([a for a in args if not a.startswith("-")] == plan["planned_units"]
            and [a for a in args if a.startswith("-") and a != f"-o{work}/"] == plan["compiler_options"],
            "unidades ou opções diferentes do plano")
    opened = [line.split("Processing: ", 1)[1].strip() for line in trace
              if re.match(r"^hbmk2(?:\[[^]]+\])?: Processing: ", line)]
    require(all(p in plan["files"] for p in opened) and
            list(dict.fromkeys(p for p in opened if p.lower().endswith(".hbc"))) == plan["processed_packages"],
            "dependências diferentes do plano")


def collect(area, root, view, config, requested):
    require(platform.system() == "Linux" and platform.machine() == "x86_64" and "hbmk" in config,
            "exige HBP Linux x86-64")
    cfg = config["hbmk"]
    descriptor = Path(cfg["descriptor"])
    unit = contained(root, requested) if requested else root
    require(descriptor.parent == root and not cfg["packages"] and
            all(re.fullmatch(hbmk.PATH, str(p)) for p in (area, root, descriptor, unit, cfg["binary"])),
            "use HBP na raiz, sem pacotes externos e caminhos simples")
    with closing(project.open_project(area)) as db:
        snapshot = project.snapshot_of(db, str(root), view, None)
        record = db.execute("SELECT * FROM build_evidence WHERE snapshot=? AND kind='make'", (snapshot,)).fetchone()
        require(record, "indexe o HBP antes da construção")
        context = json.loads(db.execute("SELECT context FROM project_run WHERE id=?", (snapshot,)).fetchone()[0])
        members = project.members_of(db, snapshot)
        require(all(m["generation"] and project.generation_state(db, m["generation"])[0] == "atual"
                    for m in members), "geração incompleta ou obsoleta")
        generations = [bridge.load_generation(db, snapshot, m["unit"]) for m in members
                       if not requested or m["unit"] == str(unit)]
        require(generations, "unidade fora do plano")
        inputs = {}
        for m in members:
            bridge.remember(inputs, [r[0] for r in db.execute(
                "SELECT file FROM dependency WHERE generation=?", (m["generation"],))])
    seen = discover(root, config)[0]
    require(seen == context["discovery"] and release()["release"] == context["compiler_release"],
            "perfil desatualizado")
    plan = json.loads(record["payload"])
    require(record["id"] == digest([snapshot, "make", None, plan, json.loads(record["inputs"])]),
            "plano adulterado")
    sources, flags, _ = hbmk.native_replay(plan)
    require(not sources and not plan["excluded_inputs"] and
            set(plan["planned_units"]) == {m["unit"] for m in members}, "somente PRGs do plano completo")
    require(all(not Path(p).is_symlink() for p in seen["hbmk"]["files"])
            and not any(p.is_symlink() for p in root.glob("*.a")), "descritor ou archive simbólico")
    for path in seen["hbmk"]["files"]:
        hbmk.reviewed(Path(path), Path(path).read_bytes())
    bridge.remember(inputs, [cfg["binary"], *seen["hbmk"]["files"], *root.glob("*.a"),
                             *(shutil.which(t, path=os.defpath) for t in
                               ("gcc", "clang", "ld", "readelf", "nm", "ar"))])
    folder = Path(tempfile.mkdtemp(prefix="product-", dir=area))
    work = folder / "work"
    work.mkdir()
    binary, mapping = folder / "program", folder / "link.map"
    prepared = {}
    watches = set()
    for row, data in generations:
        source_name, indexed, replay, names, elapsed = prepare(area, folder, flags, inputs, row, data)
        require(source_name not in prepared, "colisão de C gerado")
        prepared[source_name] = row, data, indexed, replay, elapsed
        watches.update(names)
    watches = sorted(watches)
    argv = [cfg["binary"], str(descriptor), "-width=0", "-info", "-trace", "-run-", "-autohbm-",
            "-rebuild", "-plat=linux", "-comp=gcc", f"-L{root}", f"-workdir={work}", f"-o{binary}",
            "-cflag=-MD", f"-ldflag=-Wl,-Map,{mapping}", *("-ldflag=-Wl,--trace-symbol=" + n for n in watches)]
    env = dict(ENV, HOME=str(folder), TMPDIR=str(folder), XDG_CONFIG_HOME=str(folder))
    proc = subprocess.run(argv, cwd=root, capture_output=True, timeout=120, env=env)
    require(proc.returncode == 0 and binary.is_file(), "link hbmk2 falhou: " + proc.stderr.decode()[-800:])
    log = folder / "trace"
    log.write_bytes(proc.stdout + b"\n" + proc.stderr)
    trace = log.read_text().splitlines()
    check_recipe(plan, proc.stdout.decode().splitlines(), work)
    commands = hbmk.native_commands(proc.stdout.decode(), str)
    require([c["phase"] for c in commands] == ["compile", "link"] and
            all(c["state"] == "traceonly" for c in commands) and
            commands[0]["argv"][:2] == ["gcc", "-c"] and
            [a for a in commands[0]["argv"][2:] if a.startswith("-") and a != "-MD"] == list(flags)
            and commands[1]["argv"][0] == "gcc" and "-o" + str(binary) in commands[1]["argv"],
            "receita GCC divergente")
    for dep in work.glob("*.d"):
        bridge.remember(inputs, [work / p for p in native.dependencies(dep)])
    lines = mapping.read_text().splitlines()
    require(lines.count("Linker script and memory map") == 1, "mapa GNU não reconhecido")
    loads = [root / line[5:] for line in lines if line.startswith("LOAD ")]
    bridge.remember(inputs, [*loads, *work.glob("*.d"), binary, mapping, log])
    abi = native.layout(folder, flags)
    symbols = native.elf(binary, folder, read_relocations=False)[0]
    available = bridge.archive_candidates(folder, root, watches, inputs,
                                          sorted(p.stem[3:] for p in root.glob("lib*.a")))
    units = {}
    for source_name, (row, data, indexed, replay, elapsed) in prepared.items():
        started = perf_counter()
        source = work / source_name
        obj = source.with_suffix(".o")
        caller = str(obj)
        require(commands[0]["argv"].count(str(source)) == commands[1]["argv"].count(caller)
                == loads.count(obj) == 1, "objeto ausente ou ambíguo no link/mapa GNU")
        require(source.with_suffix(".d").is_file(), "dependências GCC ausentes")
        bridge.remember(inputs, [source, obj, replay])
        preprocessed = compare(work, flags, indexed, source, replay, obj)
        table = native.table(source, obj, flags, abi, folder)
        slots = observe_slots(folder, data, table, watches, caller, trace, lines, symbols, inputs, available)
        units[str(row["id"])] = dict(generation=row["id"], unit=row["unit"], recipe=row["profile"],
            relations=data["relation_digest"], session=data["collection"]["run"],
            consumer=dict(path=caller, source=str(source), preprocessed=sha(preprocessed),
                          indexed=str(indexed), replay=str(replay), **fingerprint(obj)),
            table=table["table"], slots=slots, control_ms=round(1000*(elapsed + perf_counter()-started), 2))
    require(discover(root, config)[0] == seen, "receita mudou durante construção")
    payload = dict(origin=ORIGIN, plan=record["id"], members=[dict(m) for m in members],
                   argv=argv, environment=env, commands=commands, abi=abi,
                   product=dict(path=str(binary), **fingerprint(binary)), trace=str(log), map=str(mapping))
    if requested:
        payload.update(next(iter(units.values())))
    else:
        payload.update(units=units, format=2)
    identity = project.add_build(area, snapshot, "native", payload, inputs)
    return dict(snapshot=snapshot, build=identity, product=payload["product"], origin=ORIGIN,
                selected=sum(bool(s["selection"]) for u in units.values() for s in u["slots"].values()))


def prepare(area, folder, flags, inputs, row, data):
    started = perf_counter()
    products = data["collection"]["products"]
    generated = [p for p in products if p.endswith(".c")]
    require(len(generated) == 1, "C gerado ausente ou ambíguo")
    source_name, = generated
    indexed = area / "runs" / str(row["id"]) / "products" / source_name
    require(fingerprint(indexed) == products[source_name], "C do índice divergente")
    bridge.remember(inputs, [indexed])
    replay = folder / ("indexed-" + str(row["id"]) + ".o")
    run(["gcc", *flags, "-c", indexed, "-o", replay], folder)
    watches = sorted({s["name"] for s in native.elf(replay, folder)[0].values()
                      if s["section"] == "UND" and re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", s["name"])})
    return source_name, indexed, replay, watches, perf_counter() - started


def compare(work, flags, indexed, source, replay, obj):
    def preprocess(path):
        return run(["gcc", *flags, "-E", "-P", path], work).stdout
    preprocessed = preprocess(indexed)
    require(preprocessed == preprocess(source) and replay.read_bytes() == obj.read_bytes(),
            "C pré-processado ou objeto consumidor diferente da geração")
    return preprocessed


def observe_slots(folder, data, table, watches, caller, trace, lines, symbols, inputs, available):
    slots = {}
    for key, symbol in data["symbols"].items():
        if "slot" not in symbol:
            continue
        entry = table["rows"][symbol["slot"]]
        require(entry["name"] == symbol["name"], "slot divergente")
        rel, elf, name = entry["relocation"], entry["elf_symbol"], entry["c_symbol"]
        claim = None
        if (name in watches and rel and rel["kind"] == "R_X86_64_64" and elf
                and elf["section"] == "UND" and elf["bind"] == "GLOBAL" and not symbol.get("deferred")):
            if any(s["name"] == name and s["section"] == ".text" for s in symbols.values()):
                require(any(line.endswith(": definition of " + name) for line in trace),
                        "trace GNU sem definição reconhecida")
            claim = definition(folder, name, caller, trace, lines, symbols, inputs)
            require(any(line.endswith(f": {caller}: reference to {name}") for line in trace),
                    "trace GNU sem referência reconhecida")
        slots[key] = dict(entry=entry, symbol=symbol, selection=claim,
                          offers=[a for a in available if a["symbol"] == name])
    return slots


def query(db, root, namespace, members, args, native_id, answer):
    snapshot = answer["snapshot"]
    record = db.execute("SELECT * FROM build_evidence WHERE snapshot=? AND id=? AND kind='native'",
                        (snapshot, args.build)).fetchone()
    require(record and record["generation"] is None, "construção final ausente neste snapshot")
    payload, inputs = json.loads(record["payload"]), json.loads(record["inputs"])
    require(payload["origin"] == ORIGIN and digest([snapshot, "native", None, payload, inputs]) == args.build,
            "recibo de construção divergente")
    require(payload["members"] == [dict(m) for m in project.members_of(db, snapshot)],
            "membros de outra geração")
    plan = db.execute("SELECT * FROM build_evidence WHERE snapshot=? AND kind='make' AND id=?",
                      (snapshot, payload["plan"])).fetchone()
    require(plan and payload["plan"] == digest([snapshot, "make", None, json.loads(plan["payload"]),
                                               json.loads(plan["inputs"])]), "plano ausente ou divergente")
    answer.update(build=args.build, product=payload["product"], plan=payload["plan"], origin=ORIGIN,
                  map=payload["map"], trace=payload["trace"], consumer=payload.get("consumer"),
                  version=payload.get("format", 1))
    changed = project.changed_inputs(inputs)
    if changed:
        return dict(answer, state="stale", changed=changed, first_missing="build-input")
    require(answer["version"] in (1, 2), "formato desconhecido")
    multi = answer["version"] == 2
    units = payload["units"] if multi else {str(payload["generation"]): payload}
    evidence = {}
    for m in payload["members"]:
        gen = m["generation"]
        u = units.get(str(gen))
        if not multi and not u:
            continue
        require(u and (u["unit"], u["generation"]) == (m["unit"], gen), "geração fora da construção")
        data = json.loads(db.execute("SELECT provenance FROM generation WHERE id=?", (gen,)).fetchone()[0])
        require(data["relation_digest"] == u["relations"] == relation_digest(data, gen, m["profile"], m["unit"]),
                "coleta divergente")
        if multi:
            require(u["recipe"] == m["profile"] and u["session"] == data["collection"]["run"],
                    "receita ou sessão divergente")
        evidence[gen] = data
    selected = [m for m in members if m["generation"] in evidence]
    require(selected, "identidade fora da construção")
    body = None
    if multi and native_id:
        native_id = native_id.partition("@")[0]
        local = project.token(namespace, selected[0]["generation"], native_id)
        require(scoped(local, args.build) == args.identity, "ID de outra construção ou unidade")
        if native_id.startswith("s"):
            body = int(native_id[1:])
            gen = selected[0]["generation"]
            require(str(body) in evidence[gen]["relations"]["scopes"], "escopo ausente")
            answer.update(body=args.identity)
    page = expression_origin.query(db, root, namespace, selected, args, native_id, answer, body=body)
    for item in page["rows"]:
        unit = units[str(item["generation"])]
        if multi:
            owners = {s["owner"] for s in item["selections"]}
            scopes = evidence[item["generation"]]["relations"]["scopes"]
            emission = None
            if len(owners) == 1:
                owner, = owners
                frame = scopes.get(str(owner))
                require(frame and frame["identity"] == owner, "escopo de emissão ausente")
                local = project.token(namespace, item["generation"], "s" + str(owner))
                emission = dict(frame, id=scoped(local, args.build))
            item.update(expression=item["id"], id=scoped(item["id"], args.build),
                        consumer=unit["consumer"], emission_scope=emission)
        roles = [s for s in item["selections"] if s["role"] == "C"]
        item["compiler_decision"] = item["decision"]
        item.update(installation=None, provider_source=None, dispatch=None)
        gap = "no-invocation" if item["kind"] != "call" else "compiler-selection"
        if item["kind"] == "call" and len(roles) == 1:
            slot = unit["slots"].get(str(roles[0]["symbol"]))
            gap = "symbol-slot"
            if slot:
                item.update(symbol=slot["symbol"], entry=slot["entry"], local_archive_offers=slot["offers"],
                            product_selection=slot["selection"])
                gap = ("provider-source" if slot["selection"] else "external-relocation"
                       if not slot["entry"]["relocation"] else "static-link-proof")
        if multi and item["product_selection"]:
            item["provider_source"] = physical(namespace, args.build, units, evidence, item["product_selection"])
            if item["provider_source"]:
                gap = "runtime-dispatch"
        item.update(first_missing=gap, decision="link-proven" if item["product_selection"] else "unknown")
    return page


def scoped(local, build):
    return local + "@" + digest([build, local])


def physical(namespace, build, units, evidence, claim):
    """Join the selected input to its own relocated table and native pFunc."""
    hits = []
    for unit in units.values():
        obj = unit["consumer"]
        if (obj["path"], obj["sha256"]) != (claim["object"], claim["object_sha256"]):
            continue
        gen = unit["generation"]
        data = evidence[gen]
        graph = data["relations"]
        for key, slot in unit["slots"].items():
            entry, symbol = slot["entry"], slot["symbol"]
            target = symbol.get("target")
            rel = entry["relocation"]
            if not (target and target == symbol.get("table_owner") and symbol["has_native"]
                    and symbol == data["symbols"][key] and symbol["slot"] == entry["slot"]
                    and entry["elf_symbol"] == claim["definition"] and rel and rel["kind"] == "R_X86_64_64"):
                continue
            scope = graph["scopes"].get(str(target))
            origin = graph["routine_origins"].get(str(target))
            token = data["origin_graph"].get(str(origin))
            point = scope and scope["position"]
            if not (point and scope["identity"] == target and token and token["kind"] == "physical"
                    and token["interval"] == [point["start"], point["end"]]
                    and all(token[k] == point[k] for k in ("file", "line", "column"))):
                continue
            hits.append(dict(scope, id=scoped(project.token(namespace, gen, "s" + str(target)), build),
                             unit=unit["unit"], generation=gen, recipe=unit["recipe"],
                             session=unit["session"], origin=origin,
                             symbol_id=key, symbol=symbol, entry=entry, consumer=obj))
    return hits[0] if len(hits) == 1 else None
