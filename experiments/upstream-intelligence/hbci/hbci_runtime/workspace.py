"""Project location, profile configuration and compiler recipe acquisition."""
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import subprocess
import tempfile

from build import LAB
import hbmk
from capture import ENV, capture, make_identity, make_units, fingerprint
from live import canonical, digest, recipe
from transport import require

CORE = ("src/rtl", "src/debug", "src/vm", "src/hbextern", "src/rdd",
        "src/rdd/hbsix", "src/rdd/usrrdd/rdds")
STORE = 2


def identify(root, state):
    return state.resolve() / digest(str(root))


def read(area, root):
    data = json.loads((area / "project.json").read_text())
    require(data.get("version") == STORE and data.get("root") == str(root),
            "estado incompatível ou associado a outro projeto")
    return data


@contextmanager
def lock(area, writing=False, create=False):
    if create:
        area.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(area.is_dir() and not area.is_symlink(), "projeto sem estado; use hbci init")
    for path in ("project.json", "index.sqlite", "runs", "make-cache", "replay"):
        require(not (area / path).is_symlink(), f"caminho de estado inválido: {path}")
    fd = os.open(area / "lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX if writing else fcntl.LOCK_SH)
        yield


def write(path, value):
    with tempfile.TemporaryDirectory(prefix=".write-", dir=path.parent) as tmp:
        staged = Path(tmp) / path.name
        staged.write_text(canonical(value) + "\n")
        staged.replace(path)


def init(area, root, args):
    warnings = getattr(args, "warnings", None)
    require(warnings is None or not (args.make or args.hbp), "use um perfil direto para --warnings")
    without_c53 = getattr(args, "without_c53", False)
    require(not without_c53 or not (args.make or args.hbp), "use um perfil direto para C53")
    require(root.is_dir(), "diretório do projeto indisponível")
    require(not (args.make and (args.directory or args.include or args.define or args.cwd or args.mode)),
            "perfil Make usa opções observadas; parâmetros diretos exigem outro perfil")
    if args.hbp:
        require(not (args.make or args.file or args.directory or args.include or args.define or
                     args.cwd or args.mode is not None), "perfil HBP usa opções observadas")
    else:
        require(not (args.hbmk2 or args.harbour_include or args.package),
                "--hbmk2, --harbour-include e --package exigem --hbp")
    if args.make:
        modules = list(dict.fromkeys(CORE if args.make == "core" else ("src/rtl",)))
        make_identity(root, modules)
    else:
        modules = []
    require(args.make or args.directory or args.file or args.hbp,
            "selecione --dir, --file, --make ou --hbp")
    config = dict(make=modules, files=args.file, directories=args.directory,
                  includes=args.include, defines=args.define, mode=args.mode if args.mode is not None else 3,
                  cwd=args.cwd or ".")
    if warnings is not None:
        config["warnings"] = warnings
    if without_c53:
        config["without_c53"] = True
    if getattr(args, "native_evidence", False):
        require(args.hbp and not args.package, "evidência nativa exige HBP sem pacotes externos")
    if args.hbp:
        config["hbmk"] = hbmk.profile(root, args.hbp, args.hbmk2, args.harbour_include, args.package)
        if getattr(args, "native_evidence", False):
            config["hbmk"]["protocol"] = 1
    for value in (*config["files"], *config["directories"], config["cwd"]):
        contained(root, value)
    with lock(area, writing=True, create=True):
        path = area / "project.json"
        data = read(area, root) if path.exists() else dict(version=STORE, root=str(root), profiles={})
        require(args.profile not in data["profiles"] or args.replace,
                "perfil já existe; use --replace para editar")
        data["profiles"][args.profile] = config
        write(path, data)
    return dict(project=str(root), profile=args.profile, configuration=config)


def contained(root, name):
    lexical = Path(os.path.abspath(root / name))
    require(lexical.is_relative_to(root) and lexical.resolve().is_relative_to(root),
            f"entrada fora do projeto: {name}")
    return lexical


def choose(data, name):
    profiles = sorted(data["profiles"])
    if name:
        require(name in profiles, "perfil desconhecido; disponíveis: " + ", ".join(profiles))
    elif len(profiles) == 1:
        name = profiles[0]
    else:
        require(False, "perfis ambíguos; use --profile: " + ", ".join(profiles))
    return name, data["profiles"][name]


def head(root):
    process = subprocess.run(["git", "rev-parse", "--show-toplevel", "HEAD"], cwd=root,
                             capture_output=True, text=True, timeout=10)
    if process.returncode == 0:
        top, revision = process.stdout.splitlines()
        if Path(top).resolve() == root:
            return revision
    return None


def discover(root, config):
    available = {}
    make = config["make"]
    if "hbmk" in config:
        observed = hbmk.inspect(config["hbmk"])
        return dict(head=head(root), configuration=digest(config), hbmk=observed, make_files={}), {}
    if make:
        identity = make_identity(root, make)
        for module in make:
            for unit in make_units(root, module):
                available[str(contained(root, unit))] = module
        found = {str(p) for p in (root / "src").rglob("*.prg") if p.is_file()} | available.keys()
    else:
        identity = {}
        found = {str(contained(root, entry)) for entry in config["files"]}
        for name in config["directories"]:
            directory = contained(root, name)
            found.update(str(contained(root, p)) for p in directory.rglob("*")
                         if p.suffix.lower() == ".prg" and p.is_file()
                         and not p.is_relative_to(root / "MAPA-HARBOUR"))
        available = dict.fromkeys(found)
    units = [str(contained(root, p)) for p in config["files"]] if config["files"] else sorted(available)
    if not make:
        units = sorted(available)
    require(all(unit in available for unit in units), "unidade fora dos módulos Make selecionados")
    counts = dict(discovered=len(found), eligible=len(available), selected=len(set(units)),
                  excluded=len(found - set(units)))
    return dict(head=head(root), configuration=digest(config), units=sorted(set(units)),
                make_files=identity, counts=counts), available


def replay(config, invocation, module_cwd, identity):
    options = invocation["argv"][2:]
    modes = [opt for opt in options if opt in ("-gc0", "-gc1", "-gc2", "-gc3")]
    fixed = ("-n1", "-q0", "-w3", "-es2", "-kmo", "-i-", "-l", *modes)
    includes = [os.path.normpath(opt[2:]) for opt in options if opt.startswith("-i/")]
    require(invocation["status"] == 0 and not invocation["response_files"] and len(modes) <= 1 and
            all(opt in fixed or opt.startswith("-i/") for opt in options),
            "invocação Make sem sucesso ou opção fora do subconjunto de replay")
    return config | dict(origin="receita_experimental_reproduzida", captured_recipe=identity,
                         cwd=str(module_cwd), captured_options=options, includes=includes,
                         mode=int(modes[0][-1]) if modes else 0, defines=[], effective_config=[0, 1, 0],
                         environment={key: ENV[key] for key in ("LC_ALL", "TZ", "SOURCE_DATE_EPOCH")})


def prepare(area, root, config, context, available):
    if "hbmk" in config:
        settings = config["hbmk"]
        seen = context["hbmk"]
        candidates = {p for p in seen["inputs"]
                      if Path(p).suffix.lower() == ".prg"}
        configs, failures, captures = {}, {}, []
        try:
            capture_plan = hbmk.capture_plan
            if "protocol" in settings:
                from coordinator import capture_plan
            planned, capture_data, diagnostic = capture_plan(area, settings, seen)
            captures.append((digest(capture_data), capture_data))
            require(not diagnostic, "receita hbmk2: " + (diagnostic or ""))
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            return {}, {}, captures, dict(
                discovered=len(candidates), eligible=0, selected=0, excluded=len(candidates),
                project_refusal=str(exc))
        for unit, options in planned.items():
            try:
                configs[unit] = hbmk.replay(area, unit, options, settings, capture_data)
            except (ValueError, OSError) as exc:
                failures[unit] = "replay: " + str(exc)
        return configs, failures, captures, dict(
            discovered=len(candidates), eligible=len(configs), selected=len(planned),
            excluded=len(candidates - planned.keys()))
    configs, failures, captures = recipes(area, root, config, context, available)
    return configs, failures, captures, context["counts"]


def recipes(area, root, config, context, available):
    installation = json.loads((LAB / "build/build.json").read_text())
    reference = installation["binaries"]["reference"]
    if config["make"]:
        require(fingerprint(reference["path"])["sha256"] == reference["sha256"],
                "compilador de referência alterado")
    configs, failures, captures = {}, {}, []
    cache = area / "make-cache"
    cache.mkdir(exist_ok=True)
    for module in config["make"]:
        units = [unit for unit in context["units"] if available[unit] == module]
        if not units:
            continue
        make_files = {path: rev for path, rev in context["make_files"].items()
                      if path == "Makefile" or path.startswith("config/") or path == module + "/Makefile"}
        key = digest([module, units, make_files, reference["sha256"], "objects-sampled",
                      fingerprint("/usr/bin/make")["sha256"], fingerprint("/usr/bin/gcc")["sha256"]])
        record = cache / (key + ".json")
        captured = json.loads(record.read_text()) if record.exists() else None
        if captured is None:
            with tempfile.TemporaryDirectory(prefix="capture-", dir=area) as tmp:
                objects = {"achoice", "adir", "alert", "altd", "browse", "color53",
                           "getlist", "getsys", "readvar", "wait"} if module == "src/rtl" else {
                               Path(unit).stem for unit in units[:2]}
                targets = [Path(unit).with_suffix(".o" if Path(unit).stem in objects else ".c").name
                           for unit in units]
                captured = capture(Path(tmp) / "make", root, module, targets, reference["path"])
            if captured["status"] == 0:
                write(record, captured)
        captures.append((key, captured))
        cwd = area / "replay" / module
        cwd.mkdir(parents=True, exist_ok=True)
        matches = {}
        for row in captured["invocations"]:
            if row["argv"][0] == reference["path"] and len(row["argv"]) > 1:
                matches.setdefault(row["argv"][1], []).append(row)
        for unit in units:
            try:
                invocation, = matches.get(unit, [])
                base = recipe(area, unit, [], [], 3, installation=LAB, cwd=cwd)
                identity = digest([module, make_files, invocation["argv"], ENV])
                configs[unit] = replay(base, invocation, cwd, identity)
            except (ValueError, OSError):
                failures[unit] = "receita Make ausente, ambígua ou fora do recorte: " + captured["diagnostic"][:700]

    if not config["make"]:
        for unit in context["units"]:
            try:
                configs[unit] = recipe(area, unit, [root / p for p in config["includes"]],
                                       config["defines"], config["mode"], installation=LAB,
                                       cwd=contained(root, config["cwd"]))
                if "warnings" in config:
                    configs[unit]["warnings"] = config["warnings"]
                if config.get("without_c53"):
                    configs[unit]["without_c53"] = True
            except (ValueError, OSError) as exc:
                failures[unit] = str(exc)
    return configs, failures, captures


def release():
    return json.loads((LAB / "release.json").read_text())
