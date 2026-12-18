"""Read-only experiment for trusted, self-contained HBP projects on Linux/GCC."""
import argparse
from collections import defaultdict
from functools import cache
import json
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


def scan(tools, folder, profile):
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
        log.unlink(missing_ok=True)
        run(tools / "bindings", log, module, *options, *includes, "-gh", "-q0",
            "-o" + str(folder.parent / "unit.hrb"), cwd=folder)
        logs.append(log)
        events = [json.loads(line) for line in log.read_bytes().splitlines()]
        if events[0] != {"version": 4, "event": "begin"}:
            raise ValueError("role-aware preview requires compiler stream v4")
        sources = {e["id"]: location(e) for e in events if e["event"] == "source"}
        for e in events:
            if e["event"] == "routine" and e["kind"] in ("static", "public", "local"):
                definitions[i, e["slot"]] = (module, e["kind"], e["name"])
                uses.append((sources.get(e["origin"]), module, "definition", e["name"],
                             e["kind"], ((i, e["slot"]),)))
            elif e["event"] == "role":
                roles[sources[e["origin"]]].append((module, e["kind"]))
            elif e["event"] in ("declaration", "binding") and e["origin"]:
                variables[sources.get(e["origin"])].append((module, e["event"], e["name"], e["symbol"]))
    for line in run(tools / "indexer", *logs, cwd=folder).splitlines():
        row = json.loads(line)
        uses.append((location(row["site"]), profile.modules[row["module"] - 1],
                     row["kind"], row["name"], row["status"], tuple(map(tuple, row["targets"]))))
    # A slot belongs to only one compilation. Compare destinations by module,
    # visibility and canonical name across compilations, never by slot number.
    return [(site, module, role, name, status, tuple(definitions[key] for key in targets))
            for site, module, role, name, status, targets in uses], variables, roles


def preview(tools, project, module, old, new):
    project = project.resolve(strict=True)
    if not re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", new):
        raise ValueError("preview expects an ASCII replacement")
    old = old.upper()
    if new.upper() == old:
        raise ValueError("expected a different name")
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp).resolve() / "project"
        if folder.is_relative_to(project.parent):
            raise ValueError("temporary directory must be outside the project")
        shutil.copytree(project.parent, folder, symlinks=True, ignore=shutil.ignore_patterns(".git", ".hbmk"))
        if any(p.is_symlink() for p in folder.rglob("*")):
            raise ValueError("symlinks not supported")
        # Even -traceonly can create a .hbmk directory.
        profile = discover(folder / project.name)
        if profile.exports:
            raise ValueError("HBX exports not supported")
        before, variables, roles = scan(tools, folder, profile)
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
        after, other, after_roles = scan(tools, folder, profile)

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
        if (after != expected or {moved(k): v for k, v in variables.items()} != other or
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
