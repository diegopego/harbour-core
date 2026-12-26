"""Collect C table, object and GNU link evidence for a pinned PRG generation."""
from contextlib import closing
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile

from build import sha
from capture import fingerprint, run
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


def archive_candidates(folder, libdir, symbols, inputs):
    """Read candidate definitions from the archives named by this recipe."""
    remember(inputs, [shutil.which("nm")])
    candidates = []
    for name in dict.fromkeys(LIBRARIES):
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


def link(folder, objects, libraries, watches, inputs, label, libdir):
    paths = [p for p in libdir.glob("*.a") if p.stem.removeprefix("lib") in LIBRARIES]
    remember(inputs, paths)
    executable = folder / label
    mapfile = executable.with_suffix(".map")
    argv = ["gcc", *objects, *libraries, f"-L{libdir}", "-Wl,--start-group",
            *(f"-l{lib}" for lib in LIBRARIES), "-Wl,--end-group", f"-Wl,-Map,{mapfile.name}",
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
            data = run(["ar", "p", archive, member], folder).stdout
            claim.update(archive=archive, archive_sha256=fingerprint(folder / archive)["sha256"],
                         member=member, object_sha256=sha(data))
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
                          generation=row["id"], table=table["table"], selected_slots=selected,
                          gc3_pushes=table["pushes"])


def investigate(area, snapshot, unit, archives, root, libdir, harbour=(), reverse=False, includes=()):
    flags = ("-O3", "-W", "-Wall", *(f"-I{p}" for p in includes), f"-I{root / 'include'}")
    require(platform.machine() == "x86_64" and platform.system() == "Linux",
            "adaptador ELF exige Linux x86-64")
    unit = Path(unit).resolve()
    inputs = {}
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
            candidates.extend(dict(wrapper, object=obj.name, object_sha256=product["fingerprint"]["sha256"])
                              for wrapper in wrappers if wrapper["symbol"]["bind"] == "GLOBAL")
            members.append(obj.name)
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
    installed_candidates = archive_candidates(folder, libdir, by_c_symbol, inputs)
    proven_candidates.update(c["symbol"] for c in installed_candidates)
    watches = {name: "caller.o" for name in by_c_symbol.keys() & proven_candidates}
    for candidate in candidates:
        if candidate["symbol"]["name"] in watches:
            for internal in candidate["calls"]:
                if internal["relocations"] and internal["name"] not in watches:
                    watches[internal["name"]] = f"{candidate['archive']}({candidate['object']})"
    products = [main, *extra_objects, driver, *catalog]
    def collect_link(library_order, label):
        result = link(folder, [p["object"] for p in [main, *extra_objects, driver]],
                      library_order, watches, inputs, label, libdir)
        for claim in result["selected"].values():
            confirmed = [c for c in candidates if c["symbol"]["name"] == claim["symbol"]
                         and c["object_sha256"] == claim["object_sha256"] and
                         c["archive"] == claim.get("archive") and c["object"] == claim.get("member")]
            if confirmed:
                claim.update(language="C", provider_source=confirmed[0]["source"],
                             provider_line=confirmed[0]["invocation"]["line"])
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
                       abi=abi, objects=products, archives=libraries, link=result, candidates=candidates, archive_candidates=installed_candidates)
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
        for obj in payload["objects"]:
            cwd = Path(obj["cwd"])
            argv = ["gcc", *obj["flags"], "-M", "-MF", depfile, obj["source"]]
            try:
                run(argv, cwd)
                actual = sorted({str((cwd / p).resolve()) for p in native.dependencies(depfile)})
                if actual != obj["dependencies"]:
                    changed.append(obj["source"])
            except (OSError, ValueError, subprocess.SubprocessError):
                changed.append(obj["source"])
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
