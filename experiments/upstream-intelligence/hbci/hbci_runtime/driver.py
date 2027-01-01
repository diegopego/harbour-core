#!/usr/bin/python3 -B
"""Capture real GCC argv and result. Stamp local ELF symbols before the final link."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import elf64


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stamp(obj, prefix):
    symbols, _, allocated = elf64.read(obj, 1)
    args = []
    marks = {}
    for i, s in enumerate(symbols):
        if (s["section"] == ".text" and s["type"] == 2 and s["bind"] == 1 or
                s["name"] == "symbols_table" and s["type"] == 1 and s["bind"] == 0):
            name = f"{prefix}_{i}"
            marks[i] = name
            args.extend(["--add-symbol", f"{name}={s['section']}:{s['value']},local"])
    original = obj.with_suffix(".original")
    obj.rename(original)
    subprocess.run(["/usr/bin/objcopy", *args, original, obj], check=True)
    if elf64.read(obj, 1)[2] != allocated:
        raise ValueError("seções alteradas")
    return dict(path=str(obj), before=sha(original), after=sha(obj), marks=marks)


def main():
    folder = Path(os.environ["HBCI_DRIVER"])
    role = os.environ["HBCI_ROLE"]
    argv = ["/usr/bin/gcc", *sys.argv[1:]]
    compile_only = "-c" in argv
    phase = "compile" if compile_only else "link"
    objects = []
    if not compile_only and role == "observed":
        for i, arg in enumerate(argv):
            if arg.endswith(".o") and Path(arg).parent == folder / "work":
                objects.append(stamp(Path(arg), f"hbci_local_{i}"))
    mounts, wrapper = [], []
    request = folder / "archives.json"
    if objects and request.exists():
        # Observe library resolution before changing the mount view.
        subprocess.run(argv, check=True)
        (folder / "ld.d").rename(folder / "normal.d")
        (folder / "program").rename(folder / "direct")
        mounts = json.loads(request.read_bytes())
        wrapper = ["/usr/bin/bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
                   "--bind", str(folder), str(folder)]
        for item in mounts:
            wrapper.extend(["--ro-bind", item["copy"], item["path"]])
        result = subprocess.run([*wrapper, *argv])
    else:
        result = subprocess.run(argv)
    with (folder / f"{role}-{phase}.json").open("x") as f:
        json.dump(dict(protocol=2 if mounts else 1, argv=argv, cwd=os.getcwd(), objects=objects,
                       mounts=mounts, wrapper=wrapper, status=result.returncode), f)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
