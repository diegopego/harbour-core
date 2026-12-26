"""Review gate, official hbmk2 trace, and per-PRG compiler replay."""
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile

from build import LAB, sha
from capture import ENV, fingerprint
from inventory import AUXILIARY, GENERATED
from live import digest, recipe
from transport import require

PATH = r"[A-Za-z0-9_./+-]+"
NAME = r"[A-Za-z_][A-Za-z0-9_]*(?:=[A-Za-z0-9_]+)?"
PRG_OPTION = rf"(?:-[dD]{NAME}|-q[012]?|-w[0-3]?|-es[012]|-kmo|-l|-u|-gc[03]|-i-)"
INPUTS = {".prg", ".ch", ".hbx", ".h", ".c", ".cpp", ".rc", ".po"}
DESCRIPTORS = {".hbc", ".hbm"}
REVIEWED = {Path(p).name: revision for p, revision in
            json.loads((LAB / "reviewed-hbmk2.json").read_text()).items()}
PACKAGE_FIELDS = {
    "description": r"[ -~]*",
    "incpaths": PATH,
    "libs": r"[A-Za-z0-9_ .+/-]+|\${_HB_DYNPREF}\${hb_name}\${_HB_DYNSUFF}",
    "headers": rf"{PATH}|\${{hb_name}}\.ch",
    "prgflags": rf"{PRG_OPTION}(?: +{PRG_OPTION})*",
    "mt": "yes|no",
}
CONDITION = r"(?:\{!?[A-Za-z0-9_]+(?:[&|]!?[A-Za-z0-9_]+)*\})?"
MAX_DESCRIPTOR = 256 * 1024


def valid_path(path):
    path = Path(path)
    return not path.is_absolute() and ".." not in path.parts


def reviewed(path, data):
    require(len(data) <= MAX_DESCRIPTOR, f"receita: descritor grande demais: {path}")
    if sha(data) == REVIEWED.get(path.name):
        return
    require(not any(c < 32 and c not in (9, 10, 13) for c in data),
            f"receita: caractere de controle em {path}")
    for number, line in enumerate(data.decode("utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        subject = re.sub("^" + CONDITION, "", line)
        safe = False
        if path.suffix.lower() == ".hbc":
            key, sep, value = subject.partition("=")
            safe = bool(sep and key in PACKAGE_FIELDS and re.fullmatch(PACKAGE_FIELDS[key], value))
            if key in {"incpaths", "headers", "libs"}:
                safe = safe and all(valid_path(p) for p in value.split())
        else:
            for token in subject.split():
                source = re.fullmatch(rf"(?:{PATH}|\${{hb_name}}\.hbx)", token)
                option = re.fullmatch(rf"(?:{PRG_OPTION}|-hblib|-inc|-mt|-nulrdd|-o\${{hb_(?:name|targetname)}}|-prgflag={PRG_OPTION})", token)
                if option or (source and not token.startswith("-") and valid_path(token)
                              and Path(token).suffix.lower() in INPUTS | DESCRIPTORS):
                    safe = True
                else:
                    safe = False
                    break
        require(safe, f"receita: ação ou sintaxe fora do recorte seguro: {path}:{number}")


def profile(root, descriptor, tool, include, packages):
    descriptor = (root / descriptor).resolve()
    require(descriptor.is_relative_to(root) and descriptor.suffix.lower() == ".hbp",
            "receita: selecione um .hbp interno ao projeto")
    default = root / "bin/linux/gcc/hbmk2"
    found = tool or (str(default) if default.is_file() else shutil.which("hbmk2"))
    require(found, "ambiente: hbmk2 indisponível; informe --hbmk2 ou use receita direta")
    binary = Path(found).resolve()
    require(binary.is_file() and os.access(binary, os.X_OK), "ambiente: hbmk2 não executável")
    require(binary.name == "hbmk2", "ambiente: esperado o executável hbmk2")
    default_include = binary.parents[3] / "include" if len(binary.parents) >= 4 else None
    inc = Path(include).resolve() if include else default_include
    require(inc and (inc / "hbclass.ch").is_file(), "ambiente: indique --harbour-include")
    package_paths = [Path(p).resolve() for p in packages]
    require(all(p.suffix.lower() == ".hbc" for p in package_paths), "receita: --package requer .hbc")
    require(len({p.name.lower() for p in package_paths}) == len(package_paths),
            "receita: pacotes .hbc homônimos")
    return dict(descriptor=str(descriptor), binary=str(binary), include=str(inc),
                packages=[str(p) for p in package_paths])


def local_inputs(folder):
    for parent, dirs, files in os.walk(folder, followlinks=False):
        dirs[:] = sorted(name for name in dirs if not name.startswith(".")
                        and name.lower() not in AUXILIARY | GENERATED | {"3rd", "vendor"})
        for name in sorted(files):
            path = Path(parent) / name
            if not path.is_symlink() and path.is_file() and path.suffix.lower() in INPUTS | DESCRIPTORS:
                yield path


def inspect(config):
    descriptor = Path(config["descriptor"])
    packages = list(map(Path, config["packages"]))
    inputs = list(local_inputs(descriptor.parent))
    # Package directories only contribute the explicitly offered HBC and headers.
    for package in packages:
        inputs.extend(p for p in local_inputs(package.parent) if p.suffix.lower() in {".ch", ".h"})
    sources = sorted(set(inputs) - {p for p in inputs if p.suffix.lower() in DESCRIPTORS})
    documents = {}
    for p in sorted({descriptor, *packages, *(p for p in inputs if p.suffix.lower() in DESCRIPTORS)}):
        documents[str(p)] = fingerprint(p) if p.is_file() and not p.is_symlink() else None
    binary = Path(config["binary"])
    return dict(files=documents, inputs=list(map(str, sources)),
                tool=fingerprint(binary) if binary.is_file() else None,
                automatic_locations=[p for p in ("/etc/harbour/hbmk.hbc", "/opt/harbour",
                                     "/usr/local/share/harbour", "/usr/share/harbour")
                                     if Path(p).exists()])


def capture_plan(area, config, seen):
    require(seen["tool"], "ambiente: hbmk2 desapareceu")
    require(not seen["automatic_locations"], "ambiente: busca automática externa: " + ", ".join(seen["automatic_locations"]))
    descriptor = Path(config["descriptor"])
    source_dir = descriptor.parent
    package_dirs = list(dict.fromkeys(Path(p).parent for p in config["packages"]))
    origins = [source_dir, *(p for p in package_dirs if p != source_dir)]
    with tempfile.TemporaryDirectory(prefix="hbmk-", dir=area) as temp:
        private = Path(temp)
        overlays = {origin: private / "inputs" / str(index) for index, origin in enumerate(origins)}
        reverse = {str(v): str(k) for k, v in overlays.items()}
        def shadow(path):
            for origin in sorted(overlays, key=lambda p: -len(p.parts)):
                if path.is_relative_to(origin):
                    return overlays[origin] / path.relative_to(origin)
            raise ValueError(f"receita: entrada fora da área revisada: {path}")

        ledger = {}
        for name, stamp in seen["files"].items():
            path = Path(name)
            require(stamp, f"ambiente: configuração indisponível: {path}")
            data = path.read_bytes()
            require(sha(data) == stamp["sha256"], f"receita mudou durante a captura: {path}")
            reviewed(path, data)
            target = shadow(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            ledger[name] = stamp | dict(content=data.decode("utf-8"))
        for name in seen["inputs"]:
            path = Path(name)
            target = shadow(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(path)
        binary = private / "bin/hbmk2"
        binary.parent.mkdir()
        shutil.copyfile(config["binary"], binary)
        binary.chmod(0o700)
        require(fingerprint(binary) == seen["tool"], "hbmk2 mudou durante a captura")
        command = [str(binary), *("-L" + str(shadow(p)) for p in package_dirs),
                   str(shadow(descriptor)),
                   "-width=0", "-info", "-traceonly", "-run-", "-autohbm-", "-rebuild", "-plat=linux", "-comp=gcc",
                   f"-workdir={private / 'work'}", f"-o{private / 'output'}"]
        (private / "include").mkdir()
        (private / "include/hbvm.h").symlink_to(Path(config["include"]) / "hbvm.h")
        env = dict(ENV, HOME=temp, XDG_CONFIG_HOME=temp, TMPDIR=temp, HB_INSTALL_PREFIX=temp,
                   HB_INSTALL_INC=config["include"], HB_INSTALL_BIN=str(binary.parent), HB_INSTALL_LIB=temp)
        cwd = shadow(source_dir)
        run = subprocess.run(command, env=env, cwd=cwd, capture_output=True, timeout=90)
        stdout, stderr = (data.decode("utf-8", "replace") for data in (run.stdout, run.stderr))
        def normalize(value):
            for staging, original in sorted(reverse.items(), key=lambda item: -len(item[0])):
                boundary = r"""(?=$|[/\s'"])"""
                value = re.sub(re.escape(staging) + boundary, lambda _: original, value)
            return value.replace(temp, "$CAPTURE")

        combined = stdout + stderr
        document = dict(origin="hbmk2_planned", status=run.returncode,
                        argv=list(map(normalize, command)), cwd=normalize(str(cwd)),
                        environment={key: normalize(value) for key, value in env.items()},
                        tool=seen["tool"], files=ledger, trace=normalize(stdout), diagnostic=normalize(stderr))
        used = [normalize(line.split("Processing: ", 1)[1].strip()) for line in stdout.splitlines()
                if re.match(r"^hbmk2(?:\[[^]]+\])?: Processing: ", line)]
        require(all(path in ledger for path in used), "receita: hbmk2 abriu HBC fora do conjunto revisado")
        document["processed_packages"] = [p for p in dict.fromkeys(used) if p.lower().endswith(".hbc")]
        missing = re.findall(r"(?im)^hbmk2(?:\[[^]]+\])?: Warning: Cannot find ([^ ]+\.hbc)(?: \(|$)", combined)
        if missing:
            document["missing_packages"] = sorted(set(missing))
            return {}, document, "ambiente: HBC não localizado pelo hbmk2: " + ", ".join(document["missing_packages"])
        if run.returncode or re.search(r"(?im)warning:.*(?:cannot|not found|missing)|error:|not found", combined):
            return {}, document, normalize(stderr or stdout)[:1100] or f"ambiente: hbmk2 encerrou com código {run.returncode}"
        lines = [line for line in stdout.splitlines() if line.startswith("(") and ") " in line]
        if len(lines) != 1:
            return {}, document, "receita: esperada uma única invocação Harbour planejada"
        argv = shlex.split(lines[0].split(") ", 1)[1])
        units = [normalize(arg) for arg in argv if not arg.startswith("-")
                 and Path(arg).suffix.lower() == ".prg"]
        excluded = [normalize(arg) for arg in argv if not arg.startswith("-")
                    and Path(arg).suffix.lower() != ".prg"]
        options = [normalize(arg) for arg in argv if arg.startswith("-") and arg != f"-o{private / 'work'}/"]
        document.update(planned_units=units, excluded_inputs=excluded, compiler_options=options)
        if not units:
            return {}, document, "suporte: nenhum PRG na invocação Harbour planejada"
        require(len(units) == len(set(units)) and set(units) <= set(seen["inputs"]),
                "receita: entradas PRG planejadas fora do conjunto revisado ou duplicadas")
    return dict.fromkeys(units, options), document, None


def replay(area, unit, options, config, plan):
    includes, defines, modes, starts = [], [], [], []
    fixed = re.compile(r"-q[012]?|-w[0-3]?|-es[012]|-kmo|-l|-i-|-u")
    allowed_dirs = {Path(config["descriptor"]).parent, Path(config["include"]),
                    *(Path(p).parent for p in config["packages"])}
    for opt in options:
        if opt in ("-n", "-n0", "-n1", "-n2", "-n-"):
            starts.append(2 if opt == "-n2" else 0 if opt == "-n-" else 1)
        elif opt in ("-gc0", "-gc1", "-gc2", "-gc3"):
            modes.append(int(opt[-1]))
        elif re.fullmatch(rf"-[dD]{NAME}", opt):
            defines.append(opt[2:])
        elif re.fullmatch(rf"-[iI]/{PATH}", opt):
            path = Path(opt[2:]).resolve()
            require(any(path.is_relative_to(p) for p in allowed_dirs), f"include fora da receita: {opt}")
            includes.append(os.path.normpath(opt[2:]))
        elif re.fullmatch(rf"-u\+/{PATH}", opt):
            path = Path(opt[3:]).resolve()
            require(path.suffix.lower() == ".ch" and any(path.is_relative_to(p) for p in allowed_dirs),
                    f"include obrigatório fora da receita: {opt}")
        elif not fixed.fullmatch(opt):
            raise ValueError(f"opção Harbour fora do replay: {opt}")
    require(len(starts) == 1 and len(modes) <= 1, "receita: modo Harbour ausente ou ambíguo")
    cwd = Path(config["descriptor"]).parent
    mode = modes[0] if modes else 0
    base = recipe(area, unit, includes, defines, mode, installation=LAB, cwd=cwd)
    ledger = {path: record["sha256"] for path, record in plan["files"].items()}
    return base | dict(origin="hbmk2_replay", captured_options=options, defines=defines,
                       effective_config=[0, starts[0], 0], environment=ENV,
                       captured_recipe=digest([config, plan["tool"], ledger, options]))
