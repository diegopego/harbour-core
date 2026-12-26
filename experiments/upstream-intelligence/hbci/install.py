#!/usr/bin/env python3
"""Install hbci under a user-owned prefix."""
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile

from hbci_runtime import build

VERSION = "0.2.0"
MARKER = "hbci-install-v1\n"
REQUIRED = {"gcc": 9, "ld": 2, "bison": 3, "patch": 2, "git": 2, "make": 4}
OPTIONAL = ("clang", "readelf", "ar", "hbmk2", "gprof")


def tools():
    if sys.version_info < (3, 10) or sqlite3.sqlite_version_info < (3, 37):
        raise ValueError("Python >= 3.10 e SQLite >= 3.37 são necessários")
    if (platform.system(), platform.machine()) != ("Linux", "x86_64"):
        raise ValueError("plataforma suportada: Linux x86-64")
    required, optional = {}, {}
    for name, minimum in REQUIRED.items():
        executable = shutil.which(name, path=os.defpath)
        if not executable:
            raise ValueError(f"dependência ausente: {name}")
        version = subprocess.check_output([executable, "--version"], text=True, timeout=10).splitlines()[0]
        match = re.search(r"\b(\d+)\.\d+", version)
        if not match or int(match[1]) < minimum:
            raise ValueError(f"versão incompatível: {version}")
        required[name] = {"path": executable, "version": version,
                          "sha256": build.sha(Path(executable).read_bytes())}
    for name in OPTIONAL:
        optional[name] = shutil.which(name, path=os.defpath)
    return dict(required=required, optional=optional, python=sys.version.split()[0],
                sqlite=sqlite3.sqlite_version)


def compiler_source(root):
    result = subprocess.run(["git", "rev-parse", "--verify", build.OFFICIAL + "^{commit}"],
                            cwd=root, text=True, timeout=10, capture_output=True)
    if result.returncode:
        raise ValueError(f"checkout sem a revisão oficial {build.OFFICIAL}")
    revision = result.stdout.strip()
    paths = ("src", "include", "config", "utils/hbmk2", "Makefile", "ChangeLog.txt")
    process = subprocess.run(["git", "diff", "--exit-code", "--quiet", revision, "--", *paths],
                             cwd=root, timeout=30)
    if process.returncode:
        raise ValueError(f"fontes de construção divergem de {revision}")
    # Additional headers on the compiler search path could shadow official inputs.
    extra = subprocess.check_output(
        ["git", "ls-files", "--others", "-z", "--", "include", "src/compiler", "src/pp",
         "src/common", "src/nortl", "src/main"], cwd=root, timeout=30)
    generated = {"include/hbverbld.h", "src/compiler/obj/linux/gcc/harboury.c",
                 "src/compiler/obj/linux/gcc/harboury.h", "src/pp/obj/linux/gcc/pptable.c"}
    unexpected = [p for p in os.fsdecode(extra).split("\0")
                  if p not in generated and Path(p).suffix in {".h", ".c", ".ch", ".y"}]
    if unexpected:
        raise ValueError(f"entrada de compilação adicional: {unexpected[0]}")
    return revision


def storage(prefix, create):
    prefix = prefix.resolve()
    home = prefix / "lib" / "hbci"
    if home.is_symlink() or (home.exists() and ((home / "owner").is_symlink() or
                                               (home / "owner").read_text() != MARKER)):
        raise ValueError("prefixo contém diretório hbci sem marca de propriedade")
    if create and not home.exists():
        home.mkdir(parents=True)
        (home / "owner").write_text(MARKER)
    return prefix, home


@contextmanager
def locked(home):
    fd = os.open(home / "lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def install(prefix, root):
    check = tools()
    revision = compiler_source(root)
    prefix, home = storage(prefix, True)
    launcher = prefix / "bin" / "hbci"
    target = "../lib/hbci/current/run"
    with locked(home):
        if os.path.lexists(launcher) and (not launcher.is_symlink() or os.readlink(launcher) != target):
            raise ValueError(f"executável já pertence a outra instalação: {launcher}")
        source = Path(__file__).resolve().parent
        files = [p for p in sorted((source / "hbci_runtime").rglob("*"))
                 if p.is_file() and "__pycache__" not in p.parts]
        parts = [p.read_bytes() for p in (source / "install.py", *files)]
        fingerprint = build.sha(json.dumps([revision, check["required"], check["python"], check["sqlite"],
                                            [build.sha(p) for p in parts]], sort_keys=True).encode())[:24]
        release = home / fingerprint
        reused = release.is_dir()
        if not reused:
            with tempfile.TemporaryDirectory(prefix=".install-", dir=home) as tmp:
                stage = Path(tmp) / "release"
                stage.mkdir()
                for path in files:
                    relative = path.relative_to(source / "hbci_runtime")
                    destination = stage / relative
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, destination)
                shutil.copyfile(source / "install.py", stage / "installer_source.py")
                manifest = build.build(stage / "build", root)
                compiler_source(root)
                for name, entry in manifest["binaries"].items():
                    path = Path(entry["path"])
                    entry["path"] = str(release / path.relative_to(stage))
                for path in (stage / "build").iterdir():
                    if path.name not in {"reference", "observed", "build.json"}:
                        shutil.rmtree(path) if path.is_dir() else path.unlink()
                for path in (stage / "build").glob("*/*"):
                    if path.name != "harbour":
                        path.unlink()
                (stage / "build/build.json").write_text(json.dumps(manifest, indent=2) + "\n")
                (stage / "release.json").write_text(json.dumps(dict(version=VERSION, release=fingerprint,
                                                                    compiler_revision=revision, tools=check)))
                (stage / "run").write_text(
                    '#!/bin/sh\nrelease=$(dirname -- "$(readlink -f -- "$0")")\n'
                    'exec /usr/bin/python3 -B "$release/cli.py" "$@"\n')
                (stage / "run").chmod(0o755)
                stage.rename(release)
        with tempfile.TemporaryDirectory(prefix=".activate-", dir=home) as tmp:
            link = Path(tmp) / "current"
            link.symlink_to(fingerprint)
            link.replace(home / "current")
        launcher.parent.mkdir(parents=True, exist_ok=True)
        if not launcher.is_symlink():
            launcher.symlink_to(target)
    return dict(version=VERSION, release=fingerprint, executable=str(launcher), reused=reused)


def uninstall(prefix):
    prefix, home = storage(prefix, False)
    launcher = prefix / "bin" / "hbci"
    if not home.exists():
        return dict(removed=False)
    with locked(home):
        if launcher.is_symlink() and os.readlink(launcher) == "../lib/hbci/current/run":
            launcher.unlink()
        shutil.rmtree(home)
    return dict(removed=True)


def interrupted(signum, frame):
    raise KeyboardInterrupt


def main():
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGHUP, interrupted)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "install", "uninstall"))
    parser.add_argument("--prefix", type=Path, default=Path.home() / ".local")
    parser.add_argument("--compiler-source", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "install":
            if args.compiler_source is None:
                parser.error("install requer --compiler-source")
            result = install(args.prefix, args.compiler_source.resolve())
        elif args.action == "uninstall":
            result = uninstall(args.prefix)
        else:
            result = tools()
            if args.compiler_source:
                result["compiler_revision"] = compiler_source(args.compiler_source.resolve())
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(error=str(exc)), ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
