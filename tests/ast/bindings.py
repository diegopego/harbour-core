"""Compiler binding probe for isolated test projects, never a source editor."""
from collections import defaultdict
from dataclasses import dataclass
import subprocess
from typing import Optional


@dataclass(frozen=True)
class Access:
    module: str
    owner: bytes
    line: int
    name: bytes
    scope: int
    slot: int
    owner_slot: int
    declaration: int
    kind: bytes
    span: Optional[tuple]

    @property
    def symbol(self):
        if self.scope in (1, 2) and self.owner_slot > 0:
            return self.module, self.owner, self.declaration, self.owner_slot
        return None


def resolve(work, project, module, flags, include, compiler=None, extra=(), tree=None):
    obj = work / "trace.hrb"
    args = [module, "-n", "-q0", "-w0", "-gh", "-o" + str(obj),
            *("-i" + str(folder) for folder in extra), "-i" + str(include),
            *("-d" + flag for flag in flags)]
    result = subprocess.run([work / "bindings", *args], cwd=project,
                            capture_output=True, timeout=30)
    if result.returncode:
        raise RuntimeError((module, flags, result.stdout, result.stderr))
    if compiler:
        first = obj.read_bytes()
        obj.unlink()
        subprocess.run([compiler, *args], cwd=project, check=True, timeout=30)
        if first != obj.read_bytes():
            raise RuntimeError(("instrumentation changed HRB", module, flags))
    accesses, sources, files = [], {}, {}

    def locate(key, name):
        span = None
        if key != b"0":
            file, physical, column, length = sources[key]
            path = (project / file.decode()).resolve()
            if path not in files:
                raw = path.read_bytes()
                offsets = [0]
                for part in raw.splitlines(keepends=True):
                    offsets.append(offsets[-1] + len(part))
                files[path] = raw, offsets
            raw, offsets = files[path]
            if 1 <= physical < len(offsets):
                start = offsets[physical - 1] + column
                end = start + length
                if end <= offsets[physical] and raw[start:end].upper() == name:
                    span = path, start, end
        return span

    for row in result.stderr.splitlines():
        if row.startswith(b"src\t"):
            _, key, file, line, column, length = row.split(b"\t")
            sources[key] = file, int(line), int(column), int(length)
        elif row.startswith((b"bind\t", b"decl\t", b"fold\t")):
            kind, owner, line, name, *numbers, key = row.split(b"\t")
            span = locate(key, name)
            accesses.append(Access(module, owner, int(line), name, *map(int, numbers),
                                   kind, span))
    if tree is not None:
        from syntax_tree import parse
        tree.update(parse(result.stderr, project, locate))
    return accesses


def associations(events, name):
    """Index compiler events by verified physical origin without rewriting input."""
    found = defaultdict(list)
    for event in events:
        if event.name == name:
            if event.span is None:
                raise ValueError(("missing or inconsistent source location", event))
            found[event.span].append(event)
    return found


def partition(mapping, target):
    """Separate edits exclusive to the target from spans with other bindings."""
    if target is None:
        raise ValueError("unresolved target")
    own, shared = set(), set()
    for span, accesses in mapping.items():
        if any(access.symbol == target for access in accesses):
            if any(access.symbol != target for access in accesses):
                shared.add(span)
            else:
                own.add(span)
    return own, shared
