"""Single integrated Harbour job, in-place trusted HBP, no packages or hooks."""
import json
from pathlib import Path
import subprocess
import tempfile

from build import LAB
from capture import ENV, fingerprint
import hbmk
from transport import require

ORIGIN = "hbmk2_event_v1"


def invoke(folder, cfg, seen, *, plan=False, control=False):
    desc = Path(cfg["descriptor"])
    root = desc.parent
    tool = Path(cfg["binary"])
    prefix = tool.parents[3]
    work = folder / "work"
    work.mkdir()
    require(cfg["protocol"] == 1 and not cfg["packages"] and not seen["automatic_locations"]
            and all(v for v in seen["files"].values()) and not desc.is_symlink()
            and not (root / "hbmk.hbc").exists(), "S3 exige HBP isolado sem HBC/HBM")
    hbmk.reviewed(desc, desc.read_bytes(), isolated=True)
    require(tool == prefix / "bin/linux/gcc/hbmk2" and Path(cfg["include"]) == prefix / "include",
            "use hbmk2 do checkout Core")
    env = dict(ENV, HOME=str(folder), XDG_CONFIG_HOME=str(folder), TMPDIR=str(folder),
               HB_INSTALL_PREFIX=str(prefix), HB_INSTALL_INC=cfg["include"],
               HB_INSTALL_BIN=str(tool.parent), HB_INSTALL_LIB=str(prefix / "lib/linux/gcc"))
    argv = [str(tool if control else LAB / "hbmk2"), str(desc), "-run-", "-autohbm-", "-rebuild",
            "-plat=linux", "-comp=gcc", f"-workdir={work}", f"-o{folder / 'program'}"]
    if not control:
        env["HBCI_EVENT"] = str(folder / "event")
    if plan:
        argv.append("-traceonly")
    else:
        tools = folder / "tools"
        tools.mkdir(exist_ok=True)
        wrapper = tools / "gcc"
        if not control:
            argv += ["-cflag=-MD", "-ldflag=-Wl,--dependency-file=" + str(folder / "ld.d")]
        else:
            wrapper.symlink_to(LAB / "driver.py")
        env.update(PATH=str(tools) + ":" + ENV["PATH"], HBCI_DRIVER=str(folder),
                   HBCI_ROLE="control" if control else "observed")
    proc = subprocess.run(argv, cwd=root, env=env, capture_output=True, timeout=180)
    require(proc.returncode != 96, "dependência HBC fora do protocolo S3")
    require(proc.returncode == 0, "hbmk2 falhou: " + proc.stderr.decode(errors="replace")[-500:])
    if control:
        return argv
    require(list(folder.glob("event*")) == [folder / "event1"], "evento Harbour ausente ou múltiplo")
    event = json.loads((folder / "event1").read_bytes())
    require(isinstance(event, list) and len(event) == 5 and
            all(isinstance(group, list) and all(isinstance(x, str) for x in group)
                for group in event[1:4]), "estrutura de evento incompatível")
    protocol, units, command, c, dry = event
    out = f"-o{work}/"
    require(type(protocol) is int and protocol == 1 and dry is plan and units
            and command[1:1+len(units)] == units and command.count(out) == 1
            and len(set(units+c)) == len(units+c) and set(units+c) <= set(seen["inputs"])
            and all(Path(p).suffix == ".prg" for p in units)
            and all(Path(p).suffix == ".c" for p in c), "evento de receita incompatível")
    options = [v for v in command if v not in units and v != out]
    require(len(options)+len(units)+1 == len(command), "argumentos duplicados")
    return dict(origin=ORIGIN, protocol=protocol, planned_units=units, c=c, compiler_options=options,
                tool=fingerprint(argv[0]), files=seen["files"], command=command, argv=argv,
                cwd=str(root), environment=env, planned=plan, status=proc.returncode)


def capture_plan(area, settings, seen):
    with tempfile.TemporaryDirectory(dir=area) as tmp:
        doc = invoke(Path(tmp), settings, seen, plan=True)
    return dict.fromkeys(doc["planned_units"], doc["compiler_options"]), doc, None
