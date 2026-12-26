"""Impressão de checkout, índice e ignorados, sem atualizar o índice Git."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess

from storage import ROOT, canonical


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT)


def inventory(paths):
    digest = sha256()
    seen = set()
    for path in sorted(paths):
        if not path or path in seen:
            continue
        seen.add(path)
        target = ROOT / os.fsdecode(path)
        if target.is_symlink():
            payload = os.fsencode(os.readlink(target))
        elif target.is_file():
            payload = target.read_bytes()
        else:
            payload = b""
        mode = target.lstat().st_mode if target.exists() or target.is_symlink() else None
        digest.update(canonical([os.fsdecode(path), mode, sha256(payload).hexdigest()]).encode())
    return {"files": len(seen), "sha256": digest.hexdigest()}


if __name__ == "__main__":
    index = Path(os.fsdecode(git("rev-parse", "--git-path", "index").rstrip()))
    if not index.is_absolute():
        index = ROOT / index
    print(canonical(dict(
        head=git("rev-parse", "HEAD").strip().decode(),
        index=sha256(index.read_bytes()).hexdigest(),
        status=sha256(git("status", "--porcelain=v1", "-z", "--untracked-files=all")).hexdigest(),
        visible=inventory(git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(b"\0")),
        ignored=inventory(git("ls-files", "-z", "--others", "--ignored", "--exclude-standard").split(b"\0")))))
