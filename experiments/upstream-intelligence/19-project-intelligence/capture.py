"""Capture process arguments at the Harbour and GCC boundaries of RTL Make."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from build import ROOT, OFFICIAL, sha

ENV = {"PATH": os.defpath, "LC_ALL": "C", "TZ": "UTC", "SOURCE_DATE_EPOCH": "1798067640", "GIT_OPTIONAL_LOCKS": "0"}
REVIEWED = ("Makefile", "config", "src/rtl", "include")


def fingerprint(path):
    path = Path(path)
    data = path.read_bytes()
    return dict(sha256=sha(data), bytes=len(data))


def run(argv, cwd, check=True, **kwargs):
    return subprocess.run(argv, cwd=cwd, env=dict(ENV, **({"TMPDIR": str(cwd)} if cwd != ROOT else {})),
                          capture_output=True, check=check, timeout=120, **kwargs)


def wrap():
    # Invoked via symlinks created solely inside the private build directory.
    name = Path(sys.argv[0]).name
    cwd = Path.cwd()
    spec = json.loads((cwd / "capture-tools.json").read_text())
    executable = spec[name]
    argv = [executable, *sys.argv[1:]]
    responses = {}
    for arg in argv[1:]:
        if arg.startswith("@"):
            path = cwd / arg[1:]
            if path.is_file():
                responses[arg] = fingerprint(path)
    process = subprocess.run(argv, capture_output=True, check=False)
    sys.stdout.buffer.write(process.stdout)
    sys.stderr.buffer.write(process.stderr)
    with (cwd / "invocations.jsonl").open("a") as log:
        print(json.dumps(dict(argv=argv, cwd=str(cwd), status=process.returncode,
                              diagnostics=dict(stdout=sha(process.stdout), stderr=sha(process.stderr)),
                              response_files=responses)), file=log)
    sys.exit(process.returncode)


def capture(area, targets, compiler):
    selected = sorted(set(targets))
    makefile = ROOT / "src/rtl/Makefile"
    known = {Path(p).stem for p in re.findall(r"^ +([a-zA-Z0-9_]+\.(?:prg|c)) \\$",
                                             makefile.read_text(), re.M)}
    if not selected or any(not re.fullmatch(r"[a-zA-Z0-9_]+\.o", p) or
                           Path(p).stem not in known for p in selected):
        raise ValueError("alvo fora da lista de objetos RTL revisada")
    run(["git", "diff", "--exit-code", OFFICIAL, "--", *REVIEWED], ROOT)
    untracked = run(["git", "ls-files", "--others", "--exclude-standard", "--", *REVIEWED], ROOT)
    if untracked.stdout:
        raise ValueError("configuração oficial com entradas locais não versionadas")
    area.mkdir()
    wrappers = area / "wrappers"
    wrappers.mkdir()
    for name in ("harbour", "gcc"):
        (wrappers / name).symlink_to(Path(__file__).with_name("exec-capture"))
    tools = dict(harbour=str(Path(compiler).resolve()), gcc=shutil.which("gcc", path=os.defpath))
    (area / "capture-tools.json").write_text(json.dumps(tools))
    rtl = ROOT / "src/rtl"
    command = ["make", "-f", makefile, f"TOP={rtl}/", f"GRANDP={rtl}/",
               "HB_PLATFORM=linux", "HB_COMPILER=gcc", f"HB_HOST_BIN_DIR={wrappers}",
               f"CC={wrappers / 'gcc'}", "HB_BUILD_CONTRIBS=no", "HB_USER_CFLAGS=-MD", *selected]
    result = run(command, area, check=False)
    log = area / "invocations.jsonl"
    invocations = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    if result.returncode or not invocations or any(not (area / obj).is_file() for obj in selected):
        raise ValueError(result.stderr.decode("utf-8", "replace") or "build sem produtos capturados")
    run(["git", "diff", "--exit-code", OFFICIAL, "--", *REVIEWED], ROOT)
    for row in invocations:
        row["tool"] = fingerprint(row["argv"][0])
        row["origin"] = "build_real_capturado"
        row["completeness"] = "incompleta" if row["response_files"] else "argv_e_cwd_observados"
    configs = [ROOT / "Makefile", makefile, *sorted((ROOT / "config").rglob("*.mk"))]
    return dict(config_files={str(path): fingerprint(path) for path in configs},
                origin="build_real_capturado", argv=list(map(str, command)), cwd=str(area),
                invocations=invocations, environment=ENV, targets=selected,
                products={p.name: fingerprint(p) for p in sorted(area.iterdir())
                          if p.is_file() and p.suffix in (".c", ".o", ".d")})


if __name__ == "__main__":
    wrap()
