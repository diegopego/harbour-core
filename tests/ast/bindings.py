"""Compiler binding probe for isolated test projects, never a source editor."""
from collections import defaultdict
from dataclasses import dataclass
import os
import re
import subprocess
import sys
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


def read_policy(result, project, module, private, functional):
    rows = result.stderr.splitlines()
    policies = [row.split(b"\t", 7) for row in rows if row.startswith(b"policy\t")]
    includes = {str((project / os.fsdecode(row.split(b"\t", 1)[1])).resolve())
                for row in rows if row.startswith(b"included\t")}
    includes.discard(str((project / module).resolve()))
    data = dict(mode="invalid", includes=sorted(includes))
    if result.returncode:
        data["diagnostics"] = [os.fsdecode(row) for row in rows + result.stdout.splitlines()
                               if re.search(rb"\b[EF][0-9]{4}\b", row)] or ["compiler failed"]
        return data
    if len(policies) != 1 or len(policies[0]) != 8:
        raise RuntimeError("missing or ambiguous policy for " + module)
    _, kn, dynamic, kp, allow_private, kf, objects, source = policies[0]
    if functional and kf != b"3":
        raise RuntimeError("missing functional policy for " + module)
    if kn != b"1" or (private and kp != b"1") or (project / os.fsdecode(source)).resolve() != project / module:
        raise RuntimeError("unexpected compiler settings or root for " + module)
    data.update(allowDynamic=dynamic == b"1", allowPrivate=allow_private == b"1")
    if functional:
        data["allowObjects"] = objects == b"1"
    manual = data["allowDynamic"] or data["allowPrivate"] or data.get("allowObjects")
    data["mode"] = "manual" if manual else "ordinary"
    return data


def resolve(work, project, module, flags, include, compiler=None, extra=(), tree=None,
            policy=None, private=False, options=(), functional=False, contracts=None, included=None, pp_flow=None):
    obj = work / "trace.hrb"
    args = [module, *(options or ("-n", "-w0")), "-q0", "-gh", "-o" + str(obj),
            *("-i" + str(folder) for folder in extra), "-i" + str(include),
            *("-d" + flag for flag in flags)]
    if policy is not None:
        args.extend(["-m", "-knp" if private else "-kn"])
        if functional:
            args.append("-kf3")
    result = subprocess.run([work / "bindings", *args], cwd=project,
                            capture_output=True, timeout=30)
    if policy is not None:
        policy.update(read_policy(result, project, module, private, functional))
        if policy["mode"] != "ordinary":
            return []
    if result.returncode:
        raise RuntimeError((module, flags, result.stdout, result.stderr))
    if included is not None:
        included.update((project / os.fsdecode(row.split(b"\t", 1)[1])).resolve()
                        for row in result.stderr.splitlines() if row.startswith(b"included\t"))
    if compiler:
        first = obj.read_bytes()
        obj.unlink()
        subprocess.run([compiler, *args], cwd=project, stdout=sys.stderr, check=True, timeout=30)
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
                if end <= offsets[physical] and (name is None or raw[start:end].upper() == name):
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
    if pp_flow is not None:
        pp_flow(result.stderr, locate)
    if tree is not None:
        from syntax_tree import parse
        tree.update(parse(result.stderr, project, locate))
        if contracts:
            contracts(tree, result.stderr, locate)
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
