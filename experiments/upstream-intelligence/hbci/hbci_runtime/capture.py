"""Capture process arguments at the Harbour and GCC boundaries of RTL Make."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from build import LAB, OFFICIAL, sha

ENV = {"PATH": os.defpath, "LC_ALL": "C", "TZ": "UTC", "SOURCE_DATE_EPOCH": "1798067640", "GIT_OPTIONAL_LOCKS": "0"}


def fingerprint(path):
    path = Path(path)
    data = path.read_bytes()
    return dict(sha256=sha(data), bytes=len(data))


def run(argv, cwd, check=True, **kwargs):
    return subprocess.run(argv, cwd=cwd, env=dict(ENV, TMPDIR=str(cwd)),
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


def make_identity(root, modules):
    # Only execute Makefiles checked against the supported revision. Absolute
    # TOP points back at the original module, with all outputs in the capture.
    paths = ["Makefile", "config", *(f"{module}/Makefile" for module in modules)]
    argv = ["git", "diff", "--quiet", "--exit-code", OFFICIAL, "--", *paths]
    if run(argv, root, check=False).returncode:
        raise ValueError("configuração Make diverge da revisão oficial suportada")
    untracked = run(["git", "ls-files", "--others", "-z", "--", *paths], root)
    if untracked.stdout:
        raise ValueError("configuração Make contém entradas adicionais")
    configs = [path for path in (root / "config").rglob("*") if path.is_file()]
    configs.extend(root / path for path in paths if path != "config")
    return {str(path.relative_to(root)): fingerprint(path)["sha256"] for path in sorted(configs)}


def make_units(root, module):
    text = (root / module / "Makefile").read_text()
    match = re.search(r"^PRG_SOURCES := [^\n]*\n((?:^ +[^\n]*\n)+)", text, re.M)
    if not match:
        raise ValueError(f"lista PRG_SOURCES ausente: {module}")
    return [root / module / entry for entry in re.findall(r"[a-zA-Z0-9_]+\.prg", match[1])]


def capture(area, root, module, targets, compiler):
    selected = sorted(set(targets))
    module_dir = root / module
    makefile = module_dir / "Makefile"
    if not selected or any(not re.fullmatch(r"[a-zA-Z0-9_]+\.(?:o|c)", p) for p in selected):
        raise ValueError("alvo Make fora do recorte revisado")
    area.mkdir()
    wrappers = area / "wrappers"
    wrappers.mkdir()
    for name in ("harbour", "gcc"):
        (wrappers / name).symlink_to(LAB / "exec-capture")
    tools = dict(harbour=str(Path(compiler).resolve()), gcc=shutil.which("gcc", path=os.defpath))
    (area / "capture-tools.json").write_text(json.dumps(tools))
    command = ["make", "-f", makefile, f"TOP={module_dir}/", f"GRANDP={module_dir}/",
               "HB_PLATFORM=linux", "HB_COMPILER=gcc", f"HB_HOST_BIN_DIR={wrappers}",
               f"CC={wrappers / 'gcc'}", "HB_BUILD_CONTRIBS=no", "HB_USER_CFLAGS=-MD",
               "--keep-going", *selected]
    result = run(command, area, check=False)
    log = area / "invocations.jsonl"
    invocations = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    from native import dependencies
    depfiles = {}
    for dep in sorted(area.glob("*.d")):
        depfiles[dep.name] = [str((area / path).resolve()) for path in dependencies(dep)]
    tool_ids = {path: fingerprint(path) for path in tools.values()}
    for row in invocations:
        row["tool"] = tool_ids[row["argv"][0]]
        row["origin"] = "build_real_capturado"
        row["completeness"] = "incompleta" if row["response_files"] else "argv_e_cwd_observados"
    return dict(origin="build_real_capturado", argv=list(map(str, command)), cwd=str(area),
                invocations=invocations, environment=ENV, targets=selected,
                c_depfiles=depfiles, status=result.returncode, diagnostic=result.stderr.decode("utf-8", "replace")[:2000],
                products={p.name: fingerprint(p) for p in sorted(area.iterdir())
                          if p.is_file() and p.suffix in (".c", ".o", ".d")})


if __name__ == "__main__":
    wrap()
