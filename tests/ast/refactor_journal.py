"""Linux, single editor. Durable undo receipts and per-file atomic replacement."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def receipt(root, report, edits):
    files = {name: [report["sha256"][name], digest(data)] for name, data in edits.items()}
    return encode(dict(root=str(root), operations=report["operations"], inputs=report["inputs"],
                       review=report["review"], files=files))


def target(root, name):
    p = root / name
    if (Path(name).is_absolute() or ".." in Path(name).parts or p.resolve(strict=True) != p
            or p.suffix.lower() not in (".prg", ".ch") or p.relative_to(root).parts[0] == ".hbref"):
        raise ValueError("unsafe source path: " + name)
    info = p.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("expected regular, unlinked source: " + name)
    return p


@contextmanager
def locked(root):
    import fcntl
    fd = os.open(root, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        folder = root / ".hbref"
        if folder.is_symlink():
            raise ValueError("linked journal directory")
        yield folder
    finally:
        os.close(fd)


def sync(folder):
    fd = os.open(folder, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def replace(path, data, expected=None):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            if expected is not None:
                os.fchmod(stream.fileno(), path.stat().st_mode & 0o777)
            os.fsync(stream.fileno())
            if expected is not None and digest(path.read_bytes()) != expected:
                raise ValueError("source changed during operation: " + str(path))
            os.replace(tmp, path)
            sync(path.parent)
        finally:
            tmp.unlink(missing_ok=True)


def pending(folder):
    marker = folder / "pending"
    if folder.is_symlink() or marker.is_symlink():
        raise ValueError("linked journal or marker")
    return marker.read_text() if marker.exists() else None


def restore(root, folder, key):
    if not re.fullmatch("[a-f0-9]{64}", key) or pending(folder) not in (None, key):
        raise ValueError("invalid ID or a different transaction needs recovery")
    backup = folder / key
    raw = (backup / "manifest.json").read_bytes()
    manifest = json.loads(raw)
    if digest(raw) != key or manifest["root"] != str(root):
        raise ValueError("wrong project or damaged receipt")
    # Validate every file before restoring any. A partial rollback is resumable.
    writes = []
    for i, (name, (old, new)) in enumerate(sorted(manifest["files"].items())):
        path = target(root, name)
        original = (backup / str(i)).read_bytes()
        current = digest(path.read_bytes())
        if digest(original) != old or current not in (old, new):
            raise ValueError("backup damaged or source independently edited: " + name)
        if current != old:
            writes.append((path, original, new))
    if not pending(folder):
        replace(folder / "pending", key.encode())
    for path, data, expected in reversed(writes):
        replace(path, data, expected)
    (folder / "pending").unlink()
    sync(folder)
    return dict(undone=key, restored=len(writes))


def undo(root, key):
    with locked(root) as folder:
        return restore(root, folder, key)


def apply(root, report, edits, key):
    raw = receipt(root, report, edits)
    if not edits or digest(raw) != key:
        raise ValueError("preview changed or incorrect plan ID")
    with locked(root) as folder:
        if pending(folder) is not None:
            raise ValueError("unfinished operation, use --undo " + pending(folder))
        folder.mkdir(mode=0o700, exist_ok=True)
        sync(root)
        backup = folder / key
        with tempfile.TemporaryDirectory(dir=folder) as staging:
            stage = Path(staging) / "backup"
            stage.mkdir(mode=0o700)
            replace(stage / "manifest.json", raw)
            for i, name in enumerate(sorted(edits)):
                old = target(root, name).read_bytes()
                if digest(old) != report["sha256"][name]:
                    raise ValueError("stale source: " + name)
                replace(stage / str(i), old)
            if backup.exists():
                if backup.is_symlink() or any((backup / f.name).read_bytes() != f.read_bytes()
                                              for f in stage.iterdir()):
                    raise ValueError("existing backup differs")
            else:
                os.rename(stage, backup)
                sync(folder)
        replace(folder / "pending", key.encode())
        try:
            for name in sorted(edits):
                replace(target(root, name), edits[name], report["sha256"][name])
            (folder / "pending").unlink()
            sync(folder)
        except BaseException:
            restore(root, folder, key)
            raise
    return dict(applied=key, files=sorted(edits), backup=str(backup))
