"""Collect C table, object and GNU link evidence for a pinned PRG generation."""
from contextlib import closing
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile

from build import sha
from capture import capture, fingerprint, make_identity, run
import native
from project import add_build, generation_state, open_project
from transport import require

LIBRARIES = ("hbextern hbdebug hbvm hbrtl hblang gtcgi gtpca gtstd gttrm hbrdd hbuddall "
             "hbusrrdd rddntx rddcdx rddnsx rddfpt hbrdd hbhsx hbsix hbmacro "
             "hbpp hbcommon m dl rt pcre z gpm").split()
FIXTURES = Path(__file__).parent / "fixtures"


def remember(inputs, paths):
    for path in paths:
        path = Path(path).resolve()
        revision = fingerprint(path)["sha256"]
        require(inputs.setdefault(str(path), revision) == revision, "entrada mudou durante compilação")


def compile_c(source, target, inputs, root, flags):
    cwd = target.parent
    dep = target.with_suffix(".d")
    maps = [f"-ffile-prefix-map={root}=.", f"-ffile-prefix-map={cwd}=/experiment"]
    # Query dependencies before compilation as well as from the compiled object.
    run(["gcc", *flags, "-M", "-MF", dep, source], cwd)
    dependencies = sorted({str((cwd / p).resolve()) for p in native.dependencies(dep)})
    remember(inputs, dependencies)
    argv = ["gcc", *flags, "-g3", *maps, "-MD", "-MF", dep, "-c", source, "-o", target]
    run(argv, cwd)
    actual = sorted({str((cwd / p).resolve()) for p in native.dependencies(dep)})
    require(actual == dependencies, "dependências C divergentes entre as duas invocações")
    remember(inputs, actual)
    return dict(object=target.name, command=list(map(str, argv)), fingerprint=fingerprint(target),
                dependencies=dependencies, cwd=str(cwd), source=str(source), flags=flags)


def archive_candidates(folder, libdir, symbols, inputs, core_sequence):
    """Read candidate definitions from the archives named by this recipe."""
    remember(inputs, [shutil.which("nm")])
    candidates = []
    for name in dict.fromkeys(core_sequence):
        archive = libdir / f"lib{name}.a"
        if not archive.is_file():
            continue
        remember(inputs, [archive])
        listing = run(["nm", "-A", "-g", "--defined-only", "-P", archive], folder)
        prefix = f"{archive}["
        for line in listing.stdout.decode("utf-8", "replace").splitlines():
            location, sep, definition = line.rpartition("]: ")
            fields = definition.split()
            if sep and location.startswith(prefix) and len(fields) >= 2 and fields[0] in symbols:
                candidates.append(dict(archive=str(archive), member=location[len(prefix):],
                                       symbol=fields[0], nm_type=fields[1], evidence="archive_symbol"))
    return candidates


def archive_source(folder, data, name, inputs):
    """Resolve a selected symbol inside its exact archive member."""
    tool = shutil.which("addr2line", path=os.defpath)
    if not tool:
        return {"state": "missing", "reason": "addr2line_unavailable"}
    remember(inputs, [tool])
    with tempfile.TemporaryDirectory(prefix="member-", dir=folder) as scratch:
        obj = Path(scratch) / "member.o"
        obj.write_bytes(data)
        symbols, _ = native.elf(obj, folder, read_relocations=False)
        matches = [s for s in symbols.values()
                   if s["name"] == name and s["kind"] == "FUNC" and s["section"].startswith(".")]
        if len(matches) != 1:
            return {"state": "missing", "reason": "function_not_unique"}
        symbol, = matches
        result = run([tool, "-e", obj, "-j", symbol["section"], hex(symbol["value"])], folder, check=False)
        point = result.stdout.decode("utf-8", "replace").strip()
        match = re.fullmatch(r"(.+):([1-9][0-9]*)(?: \(discriminator [0-9]+\))?", point)
        if result.returncode or not match or match[1] == "??":
            files = [s["name"] for s in symbols.values() if s["kind"] == "FILE"]
            return {"state": "missing", "reason": "no_debug_coordinate", "elf_file_symbols": files}
        path = Path(match[1])
        # Never infer a physical path from a basename or an unknown compilation directory.
        return {"state": "debug_line", "file": str(path), "line": int(match[2]),
                "absolute": path.is_absolute(), "object_sha256": sha(data),
                "section": symbol["section"], "offset": symbol["value"]}


def prove_rtl_source(folder, claim, libdir, compiler, inputs):
    """Use an official Make rebuild to establish source provenance of a stripped RTL member."""
    # This adapter only accepts the official Linux/GCC RTL recipe.
    archive = Path(claim["archive"]).resolve()
    member = claim["member"]
    if len(libdir.parents) < 3 or libdir.parts[-3:] != ("lib", "linux", "gcc"):
        return None
    root = libdir.parents[2]
    if archive != libdir / "libhbrtl.a" or not (root / "src/rtl/Makefile").is_file():
        return None
    make_files = make_identity(root, ["src/rtl"])
    work = Path(tempfile.mkdtemp(prefix="rtl-source-", dir=folder)) / "make"
    recipe = capture(work, root, "src/rtl", [member], compiler)
    product = recipe["products"].get(member)
    if not product or product["sha256"] != claim["object_sha256"]:
        return dict(state="missing", reason="make_object_differs", rebuilt=product)
    invocations = [row["argv"] for row in recipe["invocations"]
                   if row["status"] == 0 and f"-o{member}" in row["argv"] and "-c" in row["argv"]]
    if len(invocations) != 1:
        return dict(state="missing", reason="make_invocation_not_unique")
    argv, = invocations
    source = Path(argv[argv.index("-c") + 1]).resolve()
    if source.suffix != ".c" or not source.is_relative_to(root / "src/rtl"):
        return dict(state="missing", reason="not_physical_rtl_source")
    dependencies = sorted(set(recipe["c_depfiles"].get(Path(member).with_suffix(".d").name, [])))
    if str(source) not in dependencies:
        return dict(state="missing", reason="missing_c_dependency")
    remember(inputs, [*(root / path for path in make_files), *dependencies, argv[0]])
    require(all(inputs[str(root / path)] == value for path, value in make_files.items()),
            "Makefile alterado durante prova do fonte")
    flags = [arg for arg in argv[1:argv.index("-c")] if arg not in ("-MD", f"-o{member}")]
    debug_command = [argv[0], *flags, "-g", "-o", "coordinate.o", "-c", str(source)]
    run(debug_command, work)
    original = work / member
    debug = work / "coordinate.o"
    label = claim["symbol"]
    def entries(obj):
        return [row for row in native.elf(obj, work, read_relocations=False)[0].values()
                if row["name"] == label and row["kind"] == "FUNC" and row["section"].startswith(".")]

    baseline, instrumented = entries(original), entries(debug)
    result = dict(state="source_by_exact_make_replay", file=str(source), command=argv,
                  object_sha256=product["sha256"], dependencies=dependencies, cwd=str(work),
                  flags=flags, source_sha256=inputs[str(source)])
    objcopy = shutil.which("objcopy", path=os.defpath)
    if baseline != instrumented or len(baseline) != 1 or not objcopy:
        return result
    remember(inputs, [objcopy])
    section = baseline[0]["section"]
    for index, obj in enumerate((original, debug)):
        run([objcopy, "--dump-section", f"{section}=section-{index}", obj, work / f"copy-{index}"], work)
    if (work / "section-0").read_bytes() != (work / "section-1").read_bytes():
        return result
    point = archive_source(work, debug.read_bytes(), label, inputs)
    if point["state"] == "debug_line" and point["absolute"] and Path(point["file"]).resolve() == source:
        result.update(line=point["line"], debug_command=debug_command,
                      coordinate_evidence="matching_section_and_symbol_plus_debug_line")
    return result


def link(folder, objects, libraries, watches, inputs, label, libdir, core_sequence):
    paths = [p for p in libdir.glob("*.a") if p.stem.removeprefix("lib") in core_sequence]
    remember(inputs, paths)
    executable = folder / label
    mapfile = executable.with_suffix(".map")
    argv = ["gcc", *objects, *libraries, f"-L{libdir}", "-Wl,--start-group",
            *(f"-l{lib}" for lib in core_sequence), "-Wl,--end-group", f"-Wl,-Map,{mapfile.name}",
            *(f"-Wl,--trace-symbol={name}" for name in sorted(watches)), "-o", executable.name]
    status = run(argv, folder, check=False)
    trace = status.stderr.decode().splitlines()
    mapping = mapfile.read_text().splitlines() if mapfile.exists() else []
    actual = {(folder / line[5:]).resolve() for line in mapping if line.startswith("LOAD ")}
    remember(inputs, (path for path in actual if path.is_file()))
    selected = {}
    result = dict(command=argv, status=status.returncode, selected=selected,
                  trace=[line for line in trace if ": reference to " in line or ": definition of " in line],
                  map=fingerprint(mapfile) if mapfile.exists() else None,
                  loaded=sorted(map(str, actual)))
    if status.returncode:
        result["diagnostic"] = status.stderr.decode("utf-8", "replace")
        return result
    remember(inputs, [mapfile, executable])
    result["binary"] = fingerprint(executable)
    symbols, _ = native.elf(executable, folder, read_relocations=False)
    for name, caller in watches.items():
        suffix = f": definition of {name}"
        hits = [line.removesuffix(suffix).split(": ", 1)[-1] for line in trace if line.endswith(suffix)]
        if len(hits) != 1:
            continue
        provider = hits[0]
        claim = native.link_claim(name, caller, provider, trace, mapping, symbols)
        if not claim:
            continue
        if match := re.fullmatch(r"(.*)\(([^()]+)\)", provider):
            archive, member = match.groups()
            names = run(["ar", "t", archive], folder).stdout.splitlines()
            if names.count(os.fsencode(member)) != 1:
                continue
            data = run(["ar", "p", archive, member], folder).stdout
            claim.update(archive=archive, archive_sha256=fingerprint(folder / archive)["sha256"],
                         member=member, object_sha256=sha(data))
            claim["provider_debug"] = archive_source(folder, data, name, inputs)
        elif (folder / provider).is_file():
            claim["object_sha256"] = fingerprint(folder / provider)["sha256"]
        selected[name] = claim
    return result


def load_generation(db, snapshot, source):
    row = db.execute("SELECT g.* FROM project_member m JOIN generation g ON g.id=m.generation "
                     "WHERE m.snapshot=? AND m.unit=?", (snapshot, str(source))).fetchone()
    require(row is not None, f"unidade sem geração aceita: {source}")
    state, reason = generation_state(db, row["id"])
    require(state == "atual", reason)
    return row, json.loads(row["provenance"])


def generated(area, folder, row, provenance, filename, abi, inputs, root, flags):
    directory = area / "runs" / str(row["id"]) / "products"
    names = [name for name in provenance["collection"]["products"] if name.endswith(".c")]
    require(len(names) == 1, "esperado um único produto C")
    source = directory / names[0]
    require(fingerprint(source) == provenance["collection"]["products"][names[0]], "produto C alterado")
    obj = folder / filename
    product = compile_c(source, obj, inputs, root, flags)
    table = native.table(source, obj, flags, abi, folder, Path(row["unit"]))
    selected = {}
    for identity, symbol in provenance["symbols"].items():
        if "slot" not in symbol:
            continue
        require(symbol["slot"] < len(table["rows"]), "slot nativo fora da tabela C")
        entry = table["rows"][symbol["slot"]]
        require(entry["name"] == symbol["name"], "tabela C diverge do símbolo nativo")
        selected[identity] = entry
    embedded = {slot["c_symbol"]: table["embedded"][slot["c_symbol"]] for slot in selected.values()
                if slot["c_symbol"] in table["embedded"] and slot["relocation"] and slot["elf_symbol"] and
                slot["elf_symbol"]["section"] != "UND"}
    return product | dict(source=str(source), language="C_gerado_Harbour", embedded=embedded,
                          generation=row["id"], c_product=dict(name=source.name, **fingerprint(source)),
                          table=table["table"], selected_slots=selected,
                          gc3_pushes=table["pushes"])


def investigate(area, snapshot, unit, archives, root, libdir, harbour=(), reverse=False, includes=(),
                planned=None, prove_source=False):
    cflags = planned["cflags"] if planned else ("-O3", "-W", "-Wall")
    core_sequence = planned["libraries"] if planned else LIBRARIES
    flags = (*cflags, *(f"-I{p}" for p in includes), f"-I{root / 'include'}")
    require(platform.machine() == "x86_64" and platform.system() == "Linux",
            "adaptador ELF exige Linux x86-64")
    unit = Path(unit).resolve()
    inputs = {}
    if planned:
        remember(inputs, planned["files"])
        require(all(inputs[path] == stamp["sha256"] for path, stamp in planned["files"].items()),
                "descritor alterado desde o plano")
    with closing(open_project(area)) as db:
        db.execute("BEGIN")
        row, evidence = load_generation(db, snapshot, unit)
        extra = [load_generation(db, snapshot, Path(source).resolve()) for source in harbour]
        for member, data in [(row, evidence), *extra]:
            cfg = json.loads(member["recipe"])
            remember(inputs, (d["file"] for d in db.execute(
                "SELECT file FROM dependency WHERE generation=?", (member["id"],))))
            remember(inputs, [cfg["compiler"]["path"]])
    remember(inputs, [shutil.which(name) for name in ("gcc", "clang", "readelf", "ar", "ld")])
    folder = Path(tempfile.mkdtemp(prefix="bridge-", dir=area))
    abi = native.layout(folder, flags)
    main = generated(area, folder, row, evidence, "caller.o", abi, inputs, root, flags)
    extra_objects = [generated(area, folder, g, p, f"harbour-{i}.o", abi, inputs, root, flags)
                     for i, (g, p) in enumerate(extra)]
    # The fixture is only linked, never executed. Reused libraries are byte-identified.
    driver = compile_c(FIXTURES / "driver.c", folder / "driver.o", inputs, root, flags)
    candidates, catalog, libraries = [], [], []
    for ordinal, group in enumerate(archives):
        members = []
        for index, path in enumerate(group):
            source = Path(path).resolve()
            obj = folder / f"native-{ordinal}-{index}.o"
            product = compile_c(source, obj, inputs, root, flags)
            product.update(source=str(source), language="C_nativo")
            catalog.append(product)
            expanded = {line: text.strip() for file, line, text in native.cpp(source, flags, folder)
                        if file == str(source)}
            label = str(source.relative_to(root)) if source.is_relative_to(root) else str(source)
            wrappers = native.definitions(source, obj, flags, folder, label,
                                          lambda b: dict(sha256=sha(b), bytes=len(b)), expanded)
            candidates.extend(dict(wrapper, object=obj.name, object_sha256=product["fingerprint"]["sha256"],
                                   archive=None)
                              for wrapper in wrappers if wrapper["symbol"]["bind"] == "GLOBAL")
            members.append(obj.name)
        if planned:
            continue
        archive = f"providers-{ordinal}.a"
        run(["ar", "rcsD", archive, *members], folder)
        archived = {name: sha(run(["ar", "p", archive, name], folder).stdout) for name in members}
        for candidate in candidates:
            if candidate["object"] in archived:
                require(candidate["object_sha256"] == archived[candidate["object"]],
                        "membro diverge do objeto observado")
                candidate["archive"] = archive
        libraries.append(dict(archive=archive, fingerprint=fingerprint(folder / archive), members=archived))
    by_c_symbol = {entry["c_symbol"]: entry for entry in main["selected_slots"].values()
                   if entry["relocation"] and entry["elf_symbol"] and entry["elf_symbol"]["section"] == "UND"}
    proven_candidates = {c["symbol"]["name"] for c in candidates}
    for obj in extra_objects:
        proven_candidates.update(s["name"] for s in native.elf(folder / obj["object"], folder)[0].values()
                                 if s["kind"] == "FUNC" and s["bind"] == "GLOBAL" and s["section"] != "UND")
    installed_candidates = archive_candidates(folder, libdir, by_c_symbol, inputs, core_sequence)
    proven_candidates.update(c["symbol"] for c in installed_candidates)
    watches = {name: "caller.o" for name in by_c_symbol.keys() & proven_candidates}
    for candidate in candidates:
        if candidate["symbol"]["name"] in watches:
            for internal in candidate["calls"]:
                if internal["relocations"] and internal["name"] not in watches:
                    obj = candidate["object"]
                    watches[internal["name"]] = f"{candidate['archive']}({obj})" if candidate["archive"] else obj
    products = [main, *extra_objects, driver, *catalog]
    linked_objects = [main, *extra_objects, *(catalog if planned else []), driver]

    def collect_link(library_order, label):
        result = link(folder, [p["object"] for p in linked_objects],
                      library_order, watches, inputs, label, libdir, core_sequence)
        for claim in result["selected"].values():
            if prove_source and claim.get("archive") and claim["provider_debug"]["state"] == "missing":
                source_proof = prove_rtl_source(folder, claim, libdir,
                                                json.loads(row["recipe"])["compiler"]["path"], inputs)
                if source_proof:
                    claim["provider_source_proof"] = source_proof
                    if source_proof["state"] == "source_by_exact_make_replay":
                        claim.update(language="C", provider_source=source_proof["file"])
                        if "line" in source_proof:
                            claim["provider_line"] = source_proof["line"]
            confirmed = [c for c in candidates if c["symbol"]["name"] == claim["symbol"]
                         and c["object_sha256"] == claim["object_sha256"] and
                         c["archive"] == claim.get("archive") and
                         c["object"] == claim.get("member", claim["provider"])]
            if confirmed:
                claim.update(language="C", provider_source=confirmed[0]["source"],
                             provider_line=confirmed[0]["invocation"]["line"])
                if planned and confirmed[0].get("dwarf"):
                    claim["provider_debug"] = dict(state="debug_line", file=confirmed[0]["source"],
                                                   line=confirmed[0]["dwarf"]["line"],
                                                   object_sha256=claim["object_sha256"])
            else:
                harbour_matches = [p for p in extra_objects if p["object"] == claim["provider"]
                                   and p["fingerprint"]["sha256"] == claim["object_sha256"]]
                if harbour_matches:
                    provider = harbour_matches[0]
                    provider_row, provider_data = next((g, p) for g, p in extra if g["id"] == provider["generation"])
                    targets = {provider_data["symbols"][key]["target"] for key, val in
                               provider["selected_slots"].items() if val["c_symbol"] == claim["symbol"]}
                    target, = targets if len(targets) == 1 else (None,)
                    claim.update(language="Harbour" if target is not None else "Harbour_ou_C_embutido",
                                 provider_generation=provider_row["id"], provider_scope=target)
        return dict(origin="receita_experimental_reproduzida", mode=json.loads(row["recipe"])["mode"],
                       abi=abi, objects=products, archives=libraries, link=result, candidates=candidates,
                       archive_candidates=installed_candidates,
                       **({"hbmk2_plan": planned["id"]} if planned else {}))
    order = [archive["archive"] for archive in libraries]
    payload = collect_link(order, "linked")
    if reverse:
        alternate = collect_link(list(reversed(order)), "reversed")
        alternate_id = add_build(area, snapshot, "native", alternate, inputs, row["id"])
        payload["alternate"] = alternate_id
    identity = add_build(area, snapshot, "native", payload, inputs, row["id"])
    return identity, payload


def replay_changes(area, payload):
    """Use GCC's dependency resolution again, including new earlier headers."""
    changed = []
    with tempfile.TemporaryDirectory(prefix="cc-check-", dir=area) as temporary:
        depfile = Path(temporary) / "dependencies.d"
        source_proofs = [claim["provider_source_proof"] for claim in payload["link"]["selected"].values()
                         if claim.get("provider_source_proof", {}).get("state") == "source_by_exact_make_replay"]
        for obj in [*payload["objects"], *source_proofs]:
            cwd = Path(obj["cwd"])
            argv = ["gcc", *obj["flags"], "-M", "-MF", depfile, obj.get("source", obj.get("file"))]
            try:
                run(argv, cwd)
                actual = sorted({str((cwd / p).resolve()) for p in native.dependencies(depfile)})
                if actual != obj["dependencies"]:
                    changed.append(obj.get("source", obj.get("file")))
            except (OSError, ValueError, subprocess.SubprocessError):
                changed.append(obj.get("source", obj.get("file")))
        if payload["link"]["status"] == 0:
            link_evidence = payload["link"]
            cwd = Path(payload["objects"][0]["cwd"])
            mapping = Path(temporary) / "check.map"
            argv = [f"-Wl,-Map,{mapping}" if arg.startswith("-Wl,-Map,") else arg
                    for arg in link_evidence["command"][:-1]]
            argv.append(str(Path(temporary) / "check"))
            try:
                process = run(argv, cwd, check=False)
                loads = sorted({str((cwd / line[5:]).resolve())
                                for line in mapping.read_text().splitlines() if line.startswith("LOAD ")})
                trace = [line for line in process.stderr.decode().splitlines()
                         if ": reference to " in line or ": definition of " in line]
                if process.returncode or loads != link_evidence["loaded"] or trace != link_evidence["trace"]:
                    changed.append("linker")
            except (OSError, ValueError, subprocess.SubprocessError):
                changed.append("linker")
    return changed
