"""Inventariar o checkout sem publicar caminhos pessoais ou hashes locais."""
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args])


def names(raw):
    return sorted({os.fsdecode(name) for name in raw.split(b"\0") if name})


def snapshot():
    ignored = names(git("ls-files", "-z", "--others", "--ignored", "--exclude-standard"))
    visible = names(git("ls-files", "-z", "--cached", "--others", "--exclude-standard"))
    files = {}
    for name in sorted(set(ignored) | set(visible)):
        path = Path(name)
        if path.is_symlink():
            files[name] = ["link", os.readlink(path)]
        elif path.is_file():
            with path.open("rb") as stream:
                files[name] = ["arquivo", file_digest(stream, "sha256").hexdigest(), path.stat().st_mode]
        elif path.is_dir():
            files[name] = ["diretorio"]
        else:
            files[name] = ["indisponivel"]
    return {"ignored_count": len(ignored), "ignored": ignored, "files": files,
            "status": git("status", "--porcelain=v1", "--ignored", "-z").hex(),
            "branch": git("symbolic-ref", "--short", "HEAD").decode().strip(),
            "head": git("rev-parse", "HEAD").decode().strip(),
            "index": sha256(git("ls-files", "-z", "--stage")).hexdigest()}


if __name__ == "__main__":
    print(json.dumps(snapshot(), sort_keys=True))
