"""Compiler binding probe for isolated test projects, never a source editor."""
from collections import defaultdict
from dataclasses import dataclass
import subprocess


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

    @property
    def symbol(self):
        if self.scope in (1, 2) and self.owner_slot > 0:
            return self.module, self.owner, self.declaration, self.owner_slot
        return None


def resolve(work, project, module, flags, include, compiler=None):
    args = [module, "-n", "-q0", "-w0", "-gh", "-i" + str(include),
            *("-d" + flag for flag in flags)]
    result = subprocess.run([work / "bindings", *args], cwd=project,
                            capture_output=True, timeout=30)
    if result.returncode:
        raise RuntimeError((module, flags, result.stdout, result.stderr))
    if compiler:
        obj = (project / module).with_suffix(".hrb")
        first = obj.read_bytes()
        obj.unlink()
        subprocess.run([compiler, *args], cwd=project, check=True, timeout=30)
        if first != obj.read_bytes():
            raise RuntimeError(("instrumentation changed HRB", module, flags))
    accesses = []
    for row in result.stderr.splitlines():
        if row.startswith(b"bind\t"):
            _, owner, line, name, *numbers = row.split(b"\t")
            accesses.append(Access(module, owner, int(line), name, *map(int, numbers)))
    if not accesses:
        raise RuntimeError("missing compiler binding trace")
    return accesses


def associations(spans, read):
    """Correlate PP origins and bindings by compiling one substitution at a time.

    Only the original run determines scope. Reject changes in event alignment.
    In particular, the probe name itself is never treated as a declaration.
    """
    base = read()
    probe = b"HBORIGINPROBEZZ"
    if any(record.name == probe for record in base):
        raise ValueError("probe identifier already in use")
    found = defaultdict(list)
    covered = set()
    for span in sorted(set(spans)):
        path, start, end = span
        original = path.read_bytes()
        old = original[start:end].upper()
        try:
            path.write_bytes(original[:start] + probe + original[end:])
            trial = read()
        finally:
            path.write_bytes(original)
        if len(base) != len(trial):
            raise ValueError(("unstable compiler trace", span))
        for index, (before, after) in enumerate(zip(base, trial)):
            if (before.owner, before.line) != (after.owner, after.line):
                raise ValueError(("changed procedure or line", span))
            if before.name == after.name:
                continue
            if before.name != old or after.name != probe or index in covered:
                raise ValueError(("ambiguous reference", span))
            covered.add(index)
            found[span].append(before)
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
