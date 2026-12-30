"""Compare the active release with a separately retained build receipt."""
import hashlib
import json
import os
from pathlib import Path


def inventory(root):
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError(f"entrada inesperada: {path}")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = [
                hashlib.sha256(path.read_bytes()).hexdigest(), path.stat().st_mode & 0o111]
    return files


def record(stage, prefix, release, reference):
    if reference:
        if reference.resolve().is_relative_to(prefix) or stage.resolve().is_relative_to(prefix):
            raise ValueError("referência e construção devem ficar fora do prefixo")
        with reference.open("x") as stream:
            json.dump(dict(format=1, prefix=str(prefix), release=release, files=inventory(stage)), stream)


def check(prefix, reference):
    prefix = prefix.resolve()
    home = prefix / "lib/hbci"
    if not reference or reference.resolve().is_relative_to(prefix):
        raise ValueError("integridade indisponível sem referência externa")
    expected = json.loads(reference.read_bytes())
    release = os.readlink(home / "current")
    if (expected.get("format") != 1 or expected.get("prefix") != str(prefix)
            or expected.get("release") != release or Path(release).name != release
            or (home / release).resolve() != home / release
            or os.readlink(prefix / "bin/hbci") != "../lib/hbci/current/run"
            or (prefix / "bin/hbci").resolve() != home / release / "run"):
        raise ValueError("prefixo, lançador ou versão divergente")
    actual = inventory(home / release)
    files = expected["files"]
    if actual != files:
        changed = sorted(k for k in actual.keys() | files.keys() if actual.get(k) != files.get(k))
        raise ValueError(f"instalação divergente: {changed}")
    return dict(installation="verified", release=release, files=len(files))
