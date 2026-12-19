"""Recover one Linux/GCC Harbour compile command from a trusted hbmk2 project."""
from dataclasses import dataclass, asdict
from pathlib import Path
import re
import shlex
import subprocess

BIN = Path(__file__).resolve().parents[2] / "bin/linux/gcc"


@dataclass(frozen=True)
class Profile:
    project: str
    modules: tuple
    includes: tuple
    options: tuple
    exports: tuple

    def describe(self):
        return dict(asdict(self), includes=list(map(str, self.includes)))

    def signature(self):
        return [self.project, list(self.options), list(self.exports)]


def relocate(options, root, copy):
    result = []
    for arg in options:
        if arg.lower().startswith("-u+"):
            path = Path(arg[3:])
            if path.is_relative_to(root):
                arg = "-u+" + str(copy / path.relative_to(root))
        result.append(arg)
    return tuple(result)


def discover(path):
    path = path.resolve(strict=True)
    root = path.parent
    if path.suffix.lower() != ".hbp" or path.name.startswith("-"):
        raise ValueError("expected a trusted .hbp file")
    proc = subprocess.run([BIN / "hbmk2", path.name, "-traceonly", "-rebuild"],
                          cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, errors="replace", timeout=60)
    if proc.returncode:
        raise ValueError("hbmk2 trace failed: " + proc.stdout[-600:])
    commands = []
    for line in proc.stdout.splitlines():
        match = re.match(r"^\((.+?/harbour'?)\) (.*)$", line)
        if match and shlex.split(match[1]) == [str(BIN / "harbour")]:
            commands.append(shlex.split(match[2]))
    if len(commands) != 1:
        raise ValueError(f"expected one Harbour compiler command, got {len(commands)}")
    modules, includes, options, exports = [], [], [], []
    for arg in commands[0]:
        flag = arg.lower()
        if not arg.startswith("-") and flag.endswith((".prg", ".hbx")):
            item = (root / arg).resolve(strict=True)
            if item != (root / arg).absolute() and ".." not in Path(arg).parts:
                raise ValueError("unexpected source alias: " + arg)
            (modules if flag.endswith(".prg") else exports).append(str(item.relative_to(root)))
        elif flag.startswith("-i") and len(arg) > 2:
            directory = (root / arg[2:]).resolve(strict=True)
            if not directory.is_dir():
                raise ValueError("invalid include directory")
            includes.append(directory)
        elif flag.startswith("-u+") and len(arg) > 3:
            source = (root / arg[3:]).resolve(strict=True)
            options.append("-u+" + str(source))
        elif flag.startswith("-o"):
            continue
        elif flag == "-u" or re.fullmatch(r"-(?:n[012]?|w[0-3]?|es[012]|l-?|k[a-z0-9+-]*|d.+)", flag):
            options.append(arg)
        else:
            raise ValueError("unsupported Harbour input or option: " + arg)
    if not modules or len(modules) != len(set(modules)):
        raise ValueError("empty or duplicate PRG list")
    return Profile(path.name, tuple(modules), tuple(includes), tuple(options), tuple(exports))
