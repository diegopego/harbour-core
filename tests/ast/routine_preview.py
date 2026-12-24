"""Read-only experiment for trusted, self-contained HBP projects on Linux/GCC."""
import argparse
from collections import defaultdict, namedtuple
from functools import cache
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from hbp_profile import BIN, discover

ROOT = Path(__file__).resolve().parents[2]


def run(*args, cwd):
    proc = subprocess.run(args, cwd=cwd, capture_output=True, timeout=90)
    if proc.returncode:
        raise ValueError((proc.stdout + proc.stderr)[-600:].decode(errors="replace"))
    return proc.stdout


def build(work):
    run("sh", "tests/ast/build-probe.sh", work, "--hooks", cwd=ROOT)
    run(BIN / "hbmk2", "routines.prg", "hooks.prg", "-gtstd", "-w3", "-es2",
        "-o" + str(work / "indexer"), "-q0", "-quiet", cwd=ROOT / "tests/ast/hooks")


Unit = namedtuple("Unit", "inputs data public facts")


class ScanCache:
    """One private project copy. Fixed compiler, environment and external include roots."""

    def __init__(self, compact=True):
        self.compact = compact
        self.context = None
        self.units = {}
        self.links = {}
        self.exports = set()

    def fork(self):
        # Completed units are immutable. Only publish the new mapping on success.
        staged = ScanCache(self.compact)
        staged.context = self.context
        staged.units = self.units.copy()
        staged.links = self.links.copy()
        staged.exports = self.exports.copy()
        return staged

    def begin(self, tools, folder, profile):
        # A new file may shadow a previously resolved header or satisfy a DO.
        names = frozenset(p.relative_to(folder) for p in folder.rglob("*") if p.is_file())
        # An added header can shadow an older match, even outside the project.
        external = {p for p in profile.includes if not p.is_relative_to(folder)}
        outside = frozenset(f for p in external for f in p.rglob("*") if f.is_file())
        binaries = tuple(hashlib.sha256((tools / name).read_bytes()).digest()
                         for name in ("bindings", "indexer"))
        env = hashlib.sha256(repr(sorted(os.environ.items())).encode(errors="surrogateescape")).digest()
        context = tools, folder, profile, names, outside, binaries, env
        if context != self.context:
            self.units.clear()
            self.links.clear()
            self.exports.clear()
            self.context = context
        self.rebuilt = []
        self.digests = {}

    def digest(self, path):
        if path not in self.digests:
            self.digests[path] = hashlib.sha256(path.read_bytes()).digest()
        return self.digests[path]

    def load(self, module, folder, log, compile_unit, collect):
        if module in self.units:
            unit = self.units[module]
            if all(p.is_file() and self.digest(p) == value for p, value in unit.inputs.items()):
                return unit
        self.rebuilt.append(module)
        log.unlink(missing_ok=True)
        compile_unit()
        data, lines = read_stream(log)
        events = decode_stream(lines)
        paths = {(folder / e["file"]).resolve(strict=True) for e in events if e["event"] == "input"}
        if (folder / module).resolve() not in paths:
            raise ValueError("missing compiler input for " + module)
        volatile = any(e["event"] == "clock" for e in events)
        data, public, events = select_records(data, lines, events, self.compact)
        unit = Unit({p: self.digest(p) for p in paths}, data, public, collect(events))
        if volatile:
            self.units.pop(module, None)
        else:
            self.units[module] = unit
        return unit


def read_stream(log):
    data = log.read_bytes()
    return data, data.splitlines(keepends=True)


def decode_stream(lines):
    # The compiler emits UTF-8 JSONL. Avoid detecting an encoding per record.
    events = [json.loads(line.decode("utf-8", "surrogatepass")) for line in lines]
    if (not events or events[0] != {"version": 7, "event": "begin"} or
            events[-1]["event"] != "commit"):
        raise ValueError("expected committed compiler stream v7")
    return events


def select_records(data, lines, events, compact):
    if compact:
        # Forward original records byte for byte. The Harbour resolver only
        # consumes routines and their call sites. Keep all roles for the planner.
        ids = {e["origin"] for e in events if e["event"] in ("routineUse", "routine")}
        data = b"".join(line for line, e in zip(lines, events)
                        if e["event"] in ("begin", "commit", "routineUse", "routine")
                        or (e["event"] == "source" and e["id"] in ids))
    public = b"".join(line for line, e in zip(lines, events)
                      if e["event"] in ("begin", "commit") or
                      (e["event"] == "routine" and e["kind"] == "public"))
    # Keep only sources referenced by the planner, never expression trees.
    kinds = ("routine", "role", "declaration", "binding", "discardedBinding")
    ids = {e["origin"] for e in events if e["event"] in kinds}
    events = [e for e in events if e["event"] in kinds or (e["event"] == "source" and e["id"] in ids)]
    return data, public, events


def project_unit(module, number, events, location):
    """Collect facts from one compiler invocation. Do not resolve calls here."""
    sources = {e["id"]: location(e) for e in events if e["event"] == "source"}
    definitions, declarations, variables, roles = {}, [], [], []
    exports = []
    controls = {e["node"]: (e["name"], e["symbol"]) for e in events
                if e["event"] == "binding" and e["node"] and e["symbol"]}
    for e in events:
        if e["event"] == "routine" and e["kind"] in ("static", "public", "local"):
            key = number, e["slot"]
            definitions[key] = module, e["kind"], e["name"]
            declarations.append((sources.get(e["origin"]), module, "definition", e["name"],
                                 e["kind"], (key,)))
            if e["kind"] == "public":
                exports.append((e["name"], key))
        elif e["event"] == "role":
            site = sources.get(e["origin"])
            if e["kind"] == "next" and e["control"] in controls:
                # Only a label paired by the compiler with this loop's control.
                name, symbol = controls[e["control"]]
                variables.append((site, (module, "next", name, symbol)))
            else:
                roles.append((site, (module, e["kind"])))
        elif e["event"] in ("declaration", "binding", "discardedBinding"):
            variables.append((sources.get(e["origin"]), (module, e["event"], e["name"], e["symbol"])))
    return definitions, declarations, variables, roles, exports


def scan(tools, folder, profile, session=None):
    if session is None:
        session = ScanCache(compact=False)
    session.begin(tools, folder, profile)
    units, exports = [], set()
    roles = defaultdict(list)
    logs, definitions, uses, variables = [], {}, [], defaultdict(list)
    # hbmk2 gives one compiler working directory for all of these modules.
    options = profile.options
    includes = ["-i" + str(p) for p in profile.includes]

    @cache
    def canonical(filename):
        path = (folder / filename).resolve()
        return str(path.relative_to(folder)) if path.is_relative_to(folder) else str(path)

    def location(src):
        if not src:
            return None
        return canonical(src["file"]), src["line"], src["column"], src["length"]

    for i, module in enumerate(profile.modules, 1):
        log = folder.parent / f"{i}.jsonl"

        def compile_unit():
            run(tools / "bindings", log, module, *options, *includes, "-gh", "-q0",
                "-o" + str(folder.parent / "unit.hrb"), cwd=folder)

        unit = session.load(module, folder, log, compile_unit,
                            lambda events: project_unit(module, i, events, location))
        units.append(unit)
        logs.append(log)
        symbols, declarations, bindings, extra, public = unit.facts
        definitions.update(symbols)
        uses.extend(declarations)
        for site, value in bindings:
            variables[site].append(value)
        for site, value in extra:
            roles[site].append(value)
        exports.update(public)

    # A new export can bind a previously external call. Removal, a duplicate
    # public definition or a slot change can invalidate an earlier result.
    changed = {name for name, key in exports ^ session.exports}
    dirty = set()
    for i, unit in enumerate(units):
        previous = session.links.get(i)
        if previous is None or previous[0] is not unit or changed.intersection(previous[1]):
            dirty.add(i)
    session.rebound = [profile.modules[i] for i in sorted(dirty)]
    links = session.links.copy()
    if dirty:
        # Keep all module numbers and public exports in the Harbour resolver.
        # Only modules affected by this change need to send their calls.
        for i, (unit, log) in enumerate(zip(units, logs)):
            log.write_bytes(unit.data if i in dirty else unit.public)
            if i in dirty:
                links[i] = unit, set(), []
        for line in run(tools / "indexer", *logs, cwd=folder).splitlines():
            row = json.loads(line)
            i = row["module"] - 1
            if i not in dirty:
                raise ValueError("unexpected call in public-only stream")
            links[i][1].add(row["name"])
            links[i][2].append((location(row["site"]), profile.modules[i], row["kind"],
                                row["name"], row["status"], tuple(map(tuple, row["targets"]))))
    for i in range(len(units)):
        uses.extend(links[i][2])
    # Publish bindings only after all cross-module targets have been validated.
    result = [(site, module, role, name, status, tuple(definitions[key] for key in targets))
              for site, module, role, name, status, targets in uses]
    session.links, session.exports = links, exports
    return result, variables, roles


def prepare(project, folder):
    if folder.is_relative_to(project.parent):
        raise ValueError("temporary directory must be outside the project")
    shutil.copytree(project.parent, folder, symlinks=True, ignore=shutil.ignore_patterns(".git", ".hbmk"))
    if any(p.is_symlink() for p in folder.rglob("*")):
        raise ValueError("symlinks not supported")
    # Even -traceonly can create a .hbmk directory.
    profile = discover(folder / project.name)
    if profile.exports:
        raise ValueError("HBX exports not supported")
    return profile


def preview(tools, project, module, old, new, *, incremental=True, compact=True):
    project = project.resolve(strict=True)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp).resolve() / "project"
        profile = prepare(project, folder)
        session = ScanCache(compact=compact)
        state = scan(tools, folder, profile, session)
        return plan_copy(tools, folder, profile, state, session if incremental else ScanCache(compact),
                         module, old, new)


def plan_copy(tools, folder, profile, state, session, module, old, new):
    """Only call on a disposable working copy."""
    if not re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", new):
        raise ValueError("preview expects an ASCII replacement")
    old = old.upper()
    if new.upper() == old:
        raise ValueError("expected a different name")
    before, variables, roles = state
    matches = [targets[0] for _, owner, role, name, _, targets in before
               if (owner, role, name) == (module, "definition", old)]
    if len(matches) != 1:
        raise ValueError("expected one source definition")
    target = matches[0]
    renamed = (module, target[1], new.upper())
    groups = defaultdict(list)
    selected = set()
    for site, owner, role, name, status, targets in before:
        groups[site].append((owner, role, status, targets))
        if target in targets:
            if not site or len(targets) != 1:
                return dict(status="unresolved", module=owner, targets=targets)
            selected.add(site)
    conflicts = []
    for site in sorted(selected):
        if variables.get(site) or roles.get(site) or any(t != (target,) for _, _, _, t in groups[site]):
            conflicts.append(dict(site=site, uses=groups[site], roles=roles.get(site, []),
                                  variables=variables.get(site, [])))
    if conflicts:
        return dict(status="shared-origin", conflicts=conflicts)
    if any(role == "definition" and name == new.upper() and
           (owner == module or (target[1] == "public" and status == "public"))
           for _, owner, role, name, status, _ in before):
        return dict(status="name-in-use", name=new)
    return check_edits(tools, folder, profile, state, session, target, renamed, old, new,
                       selected, groups)


def plan_variable(tools, folder, profile, state, session, module, old, new, declaration):
    """Select by physical declaration plus owning module, including CH declarations."""
    if not re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", new) or old.upper() == new.upper():
        raise ValueError("expected a different ASCII identifier")
    old = old.upper()
    before, variables, roles = state
    matches = [(owner, symbol) for site, entries in variables.items()
               if site and site[:3] == declaration
               for owner, kind, name, symbol in entries
               if (owner, kind, name) == (module, "declaration", old)]
    if len(matches) != 1:
        raise ValueError("expected one declaration at file:line:byte-column")
    target = matches[0]
    selected = {site for site, entries in variables.items()
                if any((owner, symbol) == target for owner, _, _, symbol in entries)}
    if None in selected:
        return dict(status="unresolved")
    routines = {row[0] for row in before}
    for site in sorted(selected):
        if (site in routines or roles.get(site) or
                any((owner, symbol) != target for owner, _, _, symbol in variables[site])):
            return dict(status="shared-origin", site=site)
    return check_edits(tools, folder, profile, state, session, target, None, old, new,
                       selected, variables)


def check_edits(tools, folder, profile, state, session, target, renamed, old, new, selected, groups):
    before, variables, roles = state
    edits, files = [], {}
    for site in sorted(selected, reverse=True):
        filename, line, col, size = site
        path = folder / filename
        if not path.is_relative_to(folder) or path.suffix.lower() not in (".prg", ".ch"):
            return dict(status="outside-project", site=site)
        if path not in files:
            files[path] = path.read_bytes().split(b"\n")
        lines = files[path]
        data = lines[line - 1]
        token = data[col:col + size]
        if token.upper() != old.encode("ascii"):
            return dict(status="source-mismatch", site=site)
        edits.append(dict(site=site, old=token.decode("ascii"), new=new, occurrences=len(groups[site])))
        lines[line - 1] = data[:col] + new.encode("ascii") + data[col + size:]
    for path, lines in files.items():
        path.write_bytes(b"\n".join(lines))
    after, other, after_roles = scan(tools, folder, profile, session)

    def moved(site):
        if not site:
            return None
        filename, line, col, size = site
        shift = sum(len(new) - length for f, n, c, length in selected
                    if (f, n) == (filename, line) and c < col)
        return filename, line, col + shift, len(new) if site in selected else size

    expected = [(moved(site), owner, role, new.upper() if site in selected else name,
                 status, tuple(renamed if t == target else t for t in targets))
                for site, owner, role, name, status, targets in before]
    expected_variables = {
        moved(k): [(owner, kind, new.upper() if (owner, symbol) == target else name, symbol)
                   for owner, kind, name, symbol in entries]
        for k, entries in variables.items()
    }
    if (after != expected or expected_variables != other or
            {moved(k): v for k, v in roles.items()} != after_roles):
        return dict(status="changed-bindings")
    return dict(status="preview", target=target, edits=edits[::-1], routineEvents=len(after))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    for arg in ("module", "old", "new"):
        parser.add_argument(arg)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        try:
            build(Path(work))
            result = preview(Path(work), args.project, args.module, args.old, args.new)
        except (ValueError, OSError, subprocess.TimeoutExpired) as error:
            result = dict(status="error", detail=str(error))
        print(json.dumps(result, ensure_ascii=False))
        raise SystemExit(0 if result["status"] == "preview" else 1)
