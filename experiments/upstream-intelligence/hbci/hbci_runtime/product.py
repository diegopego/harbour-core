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
from live import digest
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
    unit = contained(root, requested)
    require(descriptor.parent == root and not cfg["packages"] and
            all(re.fullmatch(hbmk.PATH, str(p)) for p in (area, root, descriptor, unit, cfg["binary"])),
            "use HBP na raiz, sem pacotes externos e caminhos simples")
    with closing(project.open_project(area)) as db:
        snapshot = project.snapshot_of(db, str(root), view, None)
        record = db.execute("SELECT * FROM build_evidence WHERE snapshot=? AND kind='make'", (snapshot,)).fetchone()
        require(record, "indexe o HBP antes da construção")
        context = json.loads(db.execute("SELECT context FROM project_run WHERE id=?", (snapshot,)).fetchone()[0])
        row, data = bridge.load_generation(db, snapshot, unit)
        members = project.members_of(db, snapshot)
        require(all(m["generation"] and project.generation_state(db, m["generation"])[0] == "atual"
                    for m in members), "geração incompleta ou obsoleta")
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
    products = data["collection"]["products"]
    source_name, = [p for p in products if p.endswith(".c")]
    indexed = area / "runs" / str(row["id"]) / "products" / source_name
    require(fingerprint(indexed) == products[source_name], "C do índice divergente")
    bridge.remember(inputs, [indexed])
    replay = folder / "indexed.o"
    run(["gcc", *flags, "-c", indexed, "-o", replay], folder)
    watches = sorted({s["name"] for s in native.elf(replay, folder)[0].values()
                      if s["section"] == "UND" and re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", s["name"])})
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
    source = work / source_name
    obj = source.with_suffix(".o")
    caller = str(obj)
    require([c["phase"] for c in commands] == ["compile", "link"] and
            commands[0]["argv"][:2] == ["gcc", "-c"] and
            [a for a in commands[0]["argv"][2:] if a.startswith("-") and a != "-MD"] == list(flags)
            and str(source) in commands[0]["argv"] and caller in commands[1]["argv"]
            and "-o" + str(binary) in commands[1]["argv"], "receita GCC divergente")
    def preprocess(path):
        return run(["gcc", *flags, "-E", "-P", path], work).stdout
    preprocessed = preprocess(indexed)
    require(preprocessed == preprocess(source) and replay.read_bytes() == obj.read_bytes(),
            "C pré-processado ou objeto consumidor diferente da geração")
    for dep in work.glob("*.d"):
        bridge.remember(inputs, [work / p for p in native.dependencies(dep)])
    require(source.with_suffix(".d").is_file(), "dependências GCC ausentes")
    lines = mapping.read_text().splitlines()
    loads = [root / line[5:] for line in lines if line.startswith("LOAD ")]
    bridge.remember(inputs, [*loads, *work.glob("*.d"), replay, binary, mapping, log, source, obj])
    abi = native.layout(folder, flags)
    table = native.table(source, obj, flags, abi, folder)
    symbols = native.elf(binary, folder, read_relocations=False)[0]
    available = bridge.archive_candidates(folder, root, watches, inputs,
                                          sorted(p.stem[3:] for p in root.glob("lib*.a")))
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
            claim = definition(folder, name, caller, trace, lines, symbols, inputs)
        slots[key] = dict(entry=entry, symbol=symbol, selection=claim,
                          offers=[a for a in available if a["symbol"] == name])
    require(discover(root, config)[0] == seen, "receita mudou durante construção")
    payload = dict(origin=ORIGIN, plan=record["id"], generation=row["id"], unit=str(unit),
                   relations=data["relation_digest"], members=[dict(m) for m in members],
                   argv=argv, environment=env, commands=commands,
                   product=dict(path=str(binary), **fingerprint(binary)), trace=str(log), map=str(mapping),
                   consumer=dict(path=caller, source=str(source), preprocessed=sha(preprocessed),
                                 **fingerprint(obj)), abi=abi, table=table["table"], slots=slots)
    identity = project.add_build(area, snapshot, "native", payload, inputs)
    return dict(snapshot=snapshot, build=identity, product=payload["product"], origin=ORIGIN,
                selected=sum(bool(s["selection"]) for s in slots.values()))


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
                  map=payload["map"], trace=payload["trace"], consumer=payload["consumer"])
    changed = project.changed_inputs(inputs)
    if changed:
        return dict(answer, state="stale", changed=changed, first_missing="build-input")
    selected = [m for m in members if m["generation"] == payload["generation"] and m["unit"] == payload["unit"]]
    require(len(selected) == 1, "geração fora da construção")
    data = json.loads(db.execute("SELECT provenance FROM generation WHERE id=?",
                                 (payload["generation"],)).fetchone()[0])
    require(data["relation_digest"] == payload["relations"], "coleta divergente")
    page = expression_origin.query(db, root, namespace, selected, args, native_id, answer)
    for item in page["rows"]:
        roles = [s for s in item["selections"] if s["role"] == "C"]
        item["compiler_decision"] = item["decision"]
        item.update(installation=None, provider_source=None, dispatch=None)
        gap = "no-invocation" if item["kind"] != "call" else "compiler-selection"
        if item["kind"] == "call" and len(roles) == 1:
            slot = payload["slots"].get(str(roles[0]["symbol"]))
            gap = "symbol-slot"
            if slot:
                item.update(symbol=slot["symbol"], entry=slot["entry"], local_archive_offers=slot["offers"],
                            product_selection=slot["selection"])
                gap = ("provider-source" if slot["selection"] else "external-relocation"
                       if not slot["entry"]["relocation"] else "static-link-proof")
        item.update(first_missing=gap, decision="link-proven" if item["product_selection"] else "unknown")
    return page
