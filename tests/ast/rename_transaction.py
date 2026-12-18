"""Linux/GCC experimental rename transaction. Only run on trusted project copies."""
import argparse
import base64
import difflib
import fcntl
import hashlib
import json
import os
import re
import sys
from pathlib import Path
import stat
import subprocess
import tempfile

from hbp_profile import BIN
from hrb_check import normalized
from index_session import IndexSession, serve
from routine_preview import ScanCache, build, plan_copy, plan_variable, prepare, run, scan


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(root):
    files = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if {".git", ".hbmk"} & set(relative.parts):
            continue
        if path.is_symlink():
            raise ValueError("symlinks not supported")
        if path.is_file():
            files[str(relative)] = digest(path.read_bytes())
    return files


def compile_all(folder, profile):
    result = {}
    for module in profile.modules:
        out = folder.parent / "control.hrb"
        out.unlink(missing_ok=True)
        run(BIN / "harbour", module, *profile.options,
            *("-i" + str(d) for d in profile.includes), "-q0", "-gh", "-o" + str(out), cwd=folder)
        result[module] = out.read_bytes()
    return result


def validate(tools, project, module, old, new, declaration=None):
    """Prepare a fresh plan, using only compiler observations for symbol identity."""
    root = project.parent
    baseline = manifest(root)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve() / "project"
        profile = prepare(project, folder)
        if manifest(folder) != baseline:
            raise ValueError("source changed during copy")
        cache = ScanCache()
        state = scan(tools, folder, profile, cache)
        if len(cache.units) != len(profile.modules):
            raise ValueError("clock-dependent module in transaction")
        inputs = {str(p): value.hex() for paths, _, _ in cache.units.values()
                  for p, value in paths.items() if not p.is_relative_to(folder)}
        before = compile_all(folder, profile)
        args = tools, folder, profile, state, cache.fork(), module, old, new
        plan = plan_copy(*args) if declaration is None else plan_variable(*args, declaration)
        if plan["status"] != "preview":
            raise ValueError(json.dumps(plan))
        after = compile_all(folder, profile)
        affected = {owner for _, owner, _, _, _, targets in state[0] if plan["target"] in targets}
        for name in profile.modules:
            if name in affected:
                expected = normalized(before[name], old.upper().encode(), new.upper().encode())
                valid = expected == normalized(after[name], b"", b"")
            else:
                valid = before[name] == after[name]
            if not valid:
                raise ValueError("unexpected HRB change in " + name)
        names = sorted({edit["site"][0] for edit in plan["edits"]})
        changes = {}
        diff = []
        for name in names:
            original, updated = (root / name).read_bytes(), (folder / name).read_bytes()
            if digest(original) != baseline[name]:
                raise ValueError("source changed during validation")
            changes[name] = (original, updated)
            diff.extend(difflib.diff_bytes(difflib.unified_diff, original.splitlines(True),
                                          updated.splitlines(True), b"a/" + os.fsencode(name),
                                          b"b/" + os.fsencode(name)))
        plan["diff"] = b"".join(diff).decode("utf-8", "backslashreplace")
        plan["revision"] = digest(json.dumps([str(project), baseline, inputs, plan,
                                              {k: digest(v) for k, v in after.items()}],
                                             sort_keys=True).encode())
        if manifest(root) != baseline:
            raise ValueError("stale project")
        return plan, changes, baseline, inputs


def sync_dir(folder):
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def replace(path, expected, data):
    mode = path.stat().st_mode
    if path.is_symlink() or not stat.S_ISREG(mode) or path.stat().st_nlink != 1:
        raise ValueError("expected a regular unlinked source file")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fchmod(stream.fileno(), stat.S_IMODE(mode))
            os.fsync(stream.fileno())
            if path.read_bytes() != expected:
                raise ValueError("concurrent edit: " + str(path))
            os.replace(tmp, path)
            sync_dir(path.parent)
        finally:
            tmp.unlink(missing_ok=True)


def journal_for(project, revision):
    if not isinstance(revision, str) or not re.fullmatch("[0-9a-f]{64}", revision):
        raise ValueError("invalid revision")
    return project.parent.parent / (".harbour-undo-" + revision + ".json")


def restore(project, journal, revision):
    if journal.is_symlink():
        raise ValueError("unexpected journal link")
    record = json.loads(journal.read_bytes())
    if record["project"] != str(project) or record["revision"] != revision:
        raise ValueError("journal does not match project or revision")
    pending = []
    for name, (encoded, new_hash) in record["files"].items():
        path = project.parent / name
        if (path.resolve() != path or not path.is_relative_to(project.parent)
                or path.suffix.lower() not in (".prg", ".ch")):
            raise ValueError("invalid journal path")
        before = base64.b64decode(encoded, validate=True)
        current = path.read_bytes()
        if current != before:
            if digest(current) != new_hash:
                raise ValueError("newer edits prevent undo: " + name)
            pending.append((path, current, before))
    for item in reversed(pending):
        replace(*item)
    journal.unlink()
    sync_dir(journal.parent)


def execute(tools, project, revision, *args, undo=False):
    """Cooperative lock. Files are replaced individually, with a durable undo log."""
    project = project.resolve(strict=True)
    journal = journal_for(project, revision)
    fd = os.open(project.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if undo:
            restore(project, journal, revision)
            return {"status": "restored", "revision": revision}
        plan, changes, baseline, inputs = validate(tools, project, *args)
        if revision != plan["revision"]:
            raise ValueError("stale revision")
        record = dict(project=str(project), revision=revision, files={
            name: [base64.b64encode(old).decode(), digest(new)] for name, (old, new) in changes.items()})
        # Create without overwriting an existing recovery record for this revision.
        with tempfile.NamedTemporaryFile(dir=journal.parent, delete=False) as out:
            try:
                out.write(json.dumps(record).encode())
                out.flush()
                os.fsync(out.fileno())
                os.link(out.name, journal)
            finally:
                Path(out.name).unlink(missing_ok=True)
        sync_dir(journal.parent)
        try:
            if manifest(project.parent) != baseline or any(digest(Path(k).read_bytes()) != v
                                                           for k, v in inputs.items()):
                raise ValueError("project changed before apply")
            for name, (old, new) in changes.items():
                replace(project.parent / name, old, new)
                baseline[name] = digest(new)
            if manifest(project.parent) != baseline:
                raise ValueError("project changed during apply")
        except BaseException:
            restore(project, journal, revision)
            raise
        return {"status": "applied", "revision": revision, "journal": str(journal)}
    finally:
        os.close(fd)


class TransactionSession(IndexSession):
    """Opt-in writer. The normal index_session entry point stays read-only."""
    def request(self, req):
        if not isinstance(req, dict) or req.get("op") not in ("plan", "apply", "undo"):
            return super().request(req)
        op = req["op"]
        if op == "plan":
            self.refresh()
            args = tuple(req[key] for key in ("module", "old", "new"))
            if not all(isinstance(arg, str) and arg for arg in args):
                raise ValueError("expected module, old and new strings")
            site = req.get("variable")
            if site is not None:
                if (not isinstance(site, list) or len(site) != 3 or not isinstance(site[0], str)
                        or type(site[1]) is not int or type(site[2]) is not int):
                    raise ValueError("expected variable [file,line,column]")
                args += (tuple(site),)
            plan = validate(self.tools, self.project, *args)[0]
            self.pending = (self.generation, plan["revision"], args)
            return dict(generation=self.generation, plan=plan)
        if (not self.ready or type(req.get("generation")) is not int
                or req["generation"] != self.generation):
            raise ValueError("refresh required or generation mismatch")
        revision = req["revision"]
        if op == "apply":
            if getattr(self, "pending", ())[:2] != (self.generation, revision):
                raise ValueError("expected the current plan revision")
            args = self.pending[2]
        else:
            args = ()
        self.ready = False
        result = execute(self.tools, self.project, revision, *args, undo=op == "undo")
        try:
            self.refresh()
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            result["refreshError"] = str(error)
        result.update(generation=self.generation, ready=self.ready)
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("rename", nargs="*", metavar="MODULE OLD NEW")
    parser.add_argument("--variable", metavar="FILE:LINE:BYTE_COLUMN")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--session", action="store_true")
    modes.add_argument("--apply", metavar="REVISION")
    modes.add_argument("--undo", metavar="REVISION")
    opts = parser.parse_args()
    try:
        project = opts.project.resolve(strict=True)
        if opts.session:
            with tempfile.TemporaryDirectory() as tmp:
                tools = Path(tmp)
                build(tools)
                serve(TransactionSession(tools, project, tools), sys.stdin)
            raise SystemExit(0)
        if opts.undo:
            result = execute(None, project, opts.undo, undo=True)
        else:
            if len(opts.rename) != 3:
                parser.error("expected MODULE OLD NEW")
            site = None
            if opts.variable:
                file, line, column = opts.variable.rsplit(":", 2)
                site = (file, int(line), int(column))
            with tempfile.TemporaryDirectory() as tmp:
                tools = Path(tmp)
                build(tools)
                if opts.apply:
                    result = execute(tools, project, opts.apply, *opts.rename, site)
                else:
                    result = validate(tools, project, *opts.rename, site)[0]
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(json.dumps(dict(status="error", detail=str(error))))
        raise SystemExit(1)
