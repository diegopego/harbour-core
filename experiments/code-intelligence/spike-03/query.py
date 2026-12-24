"""Experimental JSONL queries over private, bounded Harbour snapshots."""
import argparse
from collections import defaultdict
from dataclasses import dataclass, replace
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PROFILES = {"default": (), "own-worker": ("-DOWN_WORKER",)}
LIMITS = ["trusted self-contained Linux/GCC HBP", "observed modules and profile only",
          "dynamic dispatch and runtime reachability unknown", "simulation only"]
DEFINITIONS = {"static", "public", "local"}
MAX_SNAPSHOTS = 8
COMPILER_REVISION = "d91a5b913ce46a6aa37274e9e31f2e374cfb1f02"


def configure(work):
    """Bind the existing consumers to the pinned, privately built tools."""
    global hp, rp, trace, identifier_uses, fragments, bins
    work = work.resolve(strict=True)
    tree = work / "tree"
    sys.path.insert(0, str(tree / "tests/ast"))
    import hbp_profile as hp
    import routine_preview as rp
    from bindings import resolve as trace
    from project_symbols import identifier_uses
    from syntax_tree import fragments
    hp.BIN = rp.BIN = bins = tree / "bin/linux/gcc"
    return work


class QueryError(ValueError):
    def __init__(self, code, message, **details):
        super().__init__(message)
        self.code = code
        self.details = details


def relative(value):
    if not isinstance(value, str) or not value or "\0" in value:
        raise QueryError("path", "expected a relative file path")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or path == Path("."):
        raise QueryError("path", "expected a relative file path")
    return path.as_posix()


def within(folder, text):
    return (folder / text).resolve()


def normalized_path(folder, text):
    path = within(folder, text)
    return path.relative_to(folder).as_posix() if path.is_relative_to(folder) else str(path)


def relocate(profile, old, new):
    return replace(profile, includes=tuple(
        new / p.relative_to(old) if p.is_relative_to(old) else p for p in profile.includes),
        options=hp.relocate(profile.options, old, new))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def location_key(source):
    return (source["file"], source["start"], source["end"]) if source else None


@dataclass
class Unit:
    events: list
    syntax: list
    diagnostics: list
    joins: dict
    valid: bool
    hrb: str | None
    inputs: dict
    bytes: int


def analyze_unit(tools, folder, module, profile, scratch):
    log, hrb = scratch / "unit.jsonl", scratch / "unit.hrb"
    for path in (log, hrb):
        path.unlink(missing_ok=True)
    includes = tuple("-i" + str(path) for path in profile.includes)
    proc = subprocess.run(
        [tools / "bindings", log, module, *profile.options, *includes,
         "-q0", "-gh", "-o" + str(hrb)], cwd=folder, capture_output=True, timeout=30)
    data = log.read_bytes() if log.exists() else b""
    valid = proc.returncode == 0
    if valid:
        events = rp.decode_stream(data.splitlines())
    else:
        events = [json.loads(line) for line in data.splitlines()]
    diagnostics = [dict(module=module, text=line.replace(str(folder) + "/", ""))
                   for line in (proc.stdout + proc.stderr).decode("utf-8", "replace").splitlines()
                   if re.search(r"\b[EWF][0-9]{4}\b", line)]
    if not valid and not diagnostics:
        diagnostics.append(dict(module=module, text=f"compiler exited with status {proc.returncode}"))
    joins = {}
    for line in proc.stderr.splitlines():
        if line.startswith(b"join\t"):
            _, key, a, src_a, size_a, b, src_b, size_b = line.split(b"\t")
            joins[key] = ((a, src_a, int(size_a)), (b, src_b, int(size_b)))
    inputs = {}
    for event in events:
        if event["event"] == "input":
            path = within(folder, event["file"])
            if not (path.is_relative_to(folder) or path.is_relative_to(bins.parents[2] / "include")):
                raise QueryError("input_boundary", "compiler input outside pinned project and includes",
                                 file=str(path))
            if path.is_file():
                inputs[normalized_path(folder, str(path))] = sha(path.read_bytes())
    if valid and module not in inputs:
        raise QueryError("compiler_stream", "successful stream has no module input", module=module)
    syntax = []
    if valid:
        tree = {}
        try:
            trace(tools.parent / "syntax", folder, module, (), bins.parents[2] / "include",
                  extra=profile.includes, options=profile.options, tree=tree)
            syntax = list(identifier_uses(tree))
        except (ValueError, RuntimeError, IndexError, KeyError) as error:
            diagnostics.append(dict(module=module, kind="coverage", text=type(error).__name__,
                                    message="syntax projection unavailable"))
    for event in events:
        if event["event"] in ("input", "source"):
            event["file"] = normalized_path(folder, event["file"])
    return Unit(events, syntax, diagnostics, joins, valid, sha(hrb.read_bytes()) if valid else None,
                inputs, len(data))


def spans(files, source):
    if source is None or source["file"] not in files:
        return None
    raw = files[source["file"]]
    # The v7 stream mixes zero/one-based producers on non-identifiers.
    # The caller verifies identifier spans against actual source bytes.
    lines = raw.split(b"\n")
    line, col, length = (source[k] for k in ("line", "column", "length"))
    if not (1 <= line <= len(lines) and 0 <= col <= col + length <= len(lines[line - 1])):
        return None
    start = sum(len(part) + 1 for part in lines[:line - 1]) + col
    return dict(file=source["file"], start=start, end=start + length)


def position(files, source):
    if source is None or source["file"] not in files:
        return None
    data = files[source["file"]]
    start = source["start"]
    return dict(source, line=1 + data.count(b"\n", 0, start),
                byteColumn=start - data.rfind(b"\n", 0, start))


def compiler_rows(tools, scratch, units):
    """Use the existing Harbour project resolver on committed emissions only."""
    paths, ordered = [], []
    for module, unit in units.items():
        if not unit.valid:
            continue
        path = scratch / f"{len(paths)}.jsonl"
        kinds = {"begin", "source", "routine", "routineUse", "commit"}
        encoded = (json.dumps(e, ensure_ascii=True) + "\n" for e in unit.events if e["event"] in kinds)
        path.write_text("".join(encoded), encoding="utf-8")
        paths.append(path)
        ordered.append(module)
    if not paths:
        return []
    result = rp.run(tools / "indexer", *paths, cwd=scratch)
    return [(ordered[row["module"] - 1], row, ordered) for row in map(json.loads, result.splitlines())]


def expression_calls(value):
    """Select named calls from the existing v7 expression projection."""
    if isinstance(value, dict):
        if value.get("kind") == "call" and value["callee"].get("kind") == "function":
            yield value["callee"]
        for child in value.values():
            yield from expression_calls(child)
    elif isinstance(value, list):
        for child in value:
            yield from expression_calls(child)


def project_view(files, units, linked):
    rows, slots, variables = [], {}, {}
    by_module = defaultdict(list)
    complete = all(unit.valid for unit in units.values())

    def emit(module, name, role, evidence, source, **fields):
        row = dict(module=module, name=name, role=role, evidence=[evidence],
                   source=position(files, source), resolution="unknown", emission="unknown")
        row.update(fields)
        rows.append(row)
        return row

    for module, unit in units.items():
        if not unit.valid:
            continue
        sources = {e["id"]: e for e in unit.events if e["event"] == "source"}

        def site(event, name):
            span = spans(files, sources.get(event["origin"]))
            if span and files[span["file"]][span["start"]:span["end"]].upper() == name.encode():
                return span
            return None

        # Variables and slots only join within this unit's compiler invocation.
        for event in unit.events:
            kind = event["event"]
            name = event.get("name", "")
            if kind == "routine" and event["kind"] in DEFINITIONS:
                row = emit(module, name, "definition", "routine", site(event, name),
                           scope=event["kind"], resolution="declaration", emission="routine-symbol")
                slots[module, event["slot"]] = row
            elif kind == "declaration":
                row = emit(module, name, "variable-declaration", kind, site(event, name),
                           scope=event["kind"], owner=event["owner"], resolution="declaration",
                           slot=event["slot"])
                variables[module, event["symbol"]] = row
            elif kind in ("binding", "discardedBinding"):
                target = variables.get((module, event["symbol"]))
                emit(module, name, "capture" if event.get("captured") else "variable-use",
                     kind, site(event, name), resolution="bound" if target else "unknown",
                     emission="discarded-operand" if kind == "discardedBinding" else "unknown",
                     candidates=[target] if target else [], slot=event["slot"])
            elif kind == "routineUse":
                by_module[module].append(event)

    native_nodes = defaultdict(list)
    offsets = defaultdict(int)
    for module, link, order in linked:
        event = by_module[module][offsets[module]]
        offsets[module] += 1
        name = link["name"]
        source = spans(files, link["site"])
        if source and files[source["file"]][source["start"]:source["end"]].upper() != name.encode():
            source = None
        candidates = [slots[order[number - 1], slot] for number, slot in link["targets"]]
        status = link["status"]
        bound = status in ("local", "static") or (complete and status == "project")
        resolution = ("bound" if bound else "ambiguous" if len(candidates) > 1 else
                      "candidate" if candidates else status)
        row = emit(module, name, link["kind"], "routineUse", source, candidates=candidates,
                   resolution=resolution, emission="native-use")
        if event["node"]:
            native_nodes[module, event["node"]].append(row)
    if any(offsets[module] != len(events) for module, events in by_module.items()):
        raise QueryError("compiler_stream", "incomplete result from project resolver")

    declarations = defaultdict(list)
    observed = defaultdict(list)
    for row in rows:
        if row["role"] == "definition":
            declarations[row["name"]].append(row)
        elif row["emission"] == "native-use":
            observed[row["module"], row["role"], row["name"], location_key(row["source"])].append(row)

    def candidates(module, name):
        local = [r for r in declarations[name] if r["module"] == module and r["scope"] != "public"]
        return local or [r for r in declarations[name] if r["scope"] == "public"]

    rows_at_site = {(r["module"], r["name"], location_key(r["source"])) for r in rows}
    for module, unit in units.items():
        token_rows = defaultdict(list)
        if unit.valid:
            sources = {e["id"]: e for e in unit.events if e["event"] == "source"}
            expansions = {e["id"]: e for e in unit.events if e["event"] == "expand"}
            for event in unit.events:
                if event["event"] != "callToken":
                    continue
                name = event["name"]
                source = spans(files, sources.get(event["origin"]))
                if source and files[source["file"]][source["start"]:source["end"]].upper() != name.encode():
                    source = None

                def locate(origin, spelling):
                    span = spans(files, sources.get(int(origin)))
                    if span and files[span["file"]][span["start"]:span["end"]].upper() == spelling:
                        return Path("/") / span["file"], span["start"], span["end"]
                    return None

                parts = fragments(unit.joins, str(event["join"]).encode(), name.encode(), "/", locate) if event["join"] else []
                matches = native_nodes[module, event["node"]]
                if len(matches) == 1 and matches[0]["name"] == name:
                    row = matches[0]
                    row["evidence"].append("callToken-same-node")
                else:
                    options = candidates(module, name)
                    row = emit(module, name, "call", "callToken", source, candidates=options,
                               resolution="ambiguous" if len(options) > 1 else
                               "candidate" if options else "unknown")
                if parts:
                    row["fragments"] = [dict(part, source=position(files, part.get("source"))) for part in parts]
                expansion = expansions.get(event["expansion"])
                if expansion:
                    row["expansion"] = dict(kind=expansion["type"],
                                            invocation=position(files, spans(files, sources.get(expansion["use"]))),
                                            rule=position(files, spans(files, sources.get(expansion["rule"]))))
                if row["emission"] != "native-use" or parts:
                    token_rows[name, location_key(source)].append(row)
        # v7 roots may show expressions removed later. Require a verified
        # physical spelling and a stream-local node before joining facts.
        trees = defaultdict(list)
        seen = set()
        sources = {e["id"]: e for e in unit.events if e["event"] == "source"}
        for event in unit.events:
            if event["event"] != "expression" or not unit.valid:
                continue
            for callee in expression_calls(event["tree"]):
                node = callee["node"]
                name = callee["name"]
                if not node or node in seen:
                    continue
                seen.add(node)
                matches = native_nodes[module, node]
                if len(matches) == 1 and matches[0]["name"] == name:
                    matches[0]["evidence"].append("expression-tree-same-node")
                    continue
                source = spans(files, sources.get(callee["origin"]))
                if source and files[source["file"]][source["start"]:source["end"]].upper() == name.encode():
                    trees[name, location_key(source)].append(source)

        counts = defaultdict(int)
        for token, role in unit.syntax:
            name = token.get("value", "").upper()
            source = token.get("source")
            if source and source["file"] not in files:
                source = None
            if role == "other":
                if source and name and (module, name, location_key(source)) not in rows_at_site:
                    emit(module, name, "identifier", "syntax-trace", source)
                continue
            if role not in ("call", "do", "address", "signature"):
                continue
            projected = [dict(part, source=position(files, part.get("source")))
                         for part in token.get("fragments", [])]
            matched = token_rows[name, location_key(source)]
            # Only collapse two observations when the physical anchors agree.
            if role == "call" and matched and matched[0].get("fragments", []) == projected:
                native = matched.pop(0)
                native["evidence"].append("syntax-trace-same-site")
                if trees[name, location_key(source)]:
                    trees[name, location_key(source)].pop()
                    native["evidence"].append("expression-tree-same-site")
                continue
            key = module, "call" if role == "do" else role, name, location_key(source)
            index = counts[key]
            counts[key] += 1
            records = observed[key]
            if index < len(records) and source and role != "do":
                # Multiplicity accounting only. No claim of a per-expansion match.
                if "syntax-trace-same-site" not in records[index]["evidence"]:
                    records[index]["evidence"].append("syntax-trace-same-site")
                continue
            if index < len(records) and not source and not token.get("fragments"):
                continue
            options = candidates(module, name)
            resolution = "ambiguous" if len(options) > 1 else "candidate" if options else "unknown"
            relation = "same-name-source-less-emission-possible" if records else "unpaired"
            row = emit(module, name, role, "syntax-trace", source, fragments=projected,
                       candidates=options, resolution=resolution, relation=relation)
            matches = trees[name, location_key(source)]
            if role == "call" and matches:
                matches.pop()
                row["evidence"].append("expression-tree-same-site")
        for (name, _), sites in trees.items():
            for source in sites:
                options = candidates(module, name)
                emit(module, name, "call", "expression-tree", source, candidates=options,
                     resolution="ambiguous" if len(options) > 1 else "candidate" if options else "unknown")
    for number, row in enumerate(rows, 1):
        row["_occurrence"] = number
    return rows


@dataclass
class Snapshot:
    id: str
    folder: Path
    profile_name: str
    profile: object
    files: dict
    units: dict
    rows: list
    rebuilt: list
    parent: str | None

    @property
    def valid(self):
        return all(unit.valid for unit in self.units.values())

    def describe(self):
        return dict(snapshot=self.id, parent=self.parent, profile=self.profile_name,
                    project=self.profile.project, modules=self.profile.modules,
                    options=[option.replace(str(self.folder), ".") for option in self.profile.options],
                    includes=[normalized_path(self.folder, str(p)) for p in self.profile.includes],
                    valid=self.valid, rebuilt=self.rebuilt, encoding="UTF-8", limits=LIMITS)

    def inspected(self, row):
        result = {k: v for k, v in row.items() if not k.startswith("_") and k != "candidates"}
        result["occurrence"] = f"{self.id}:{row['_occurrence']}"
        targets = [self.anchor(target) for target in row.get("candidates", [])]
        if row["resolution"] == "bound" and len(targets) == 1:
            result["target"] = targets[0]
        else:
            result["candidates"] = targets
        return result

    def anchor(self, row):
        return dict(snapshot=self.id, module=row["module"], name=row["name"],
                    role=row["role"], scope=row.get("scope"), source=row["source"])


def point(snapshot, file, line, column):
    raw = snapshot.files.get(file)
    if raw is None:
        raise QueryError("missing_file", "file not included in snapshot", file=file)
    lines = raw.split(b"\n")
    if (type(line) is not int or type(column) is not int or
            not 1 <= line <= len(lines) or not 1 <= column <= len(lines[line - 1])):
        raise QueryError("position", "line and byteColumn must point to a physical byte", file=file)
    return sum(len(part) + 1 for part in lines[:line - 1]) + column - 1


def contains(source, file, offset):
    return source and source["file"] == file and source["start"] <= offset < source["end"]


def replacements(snapshot, changes):
    if not isinstance(changes, list) or not changes:
        raise QueryError("edit", "expected a nonempty changes array")
    by_path = defaultdict(list)
    for edit in changes:
        if not isinstance(edit, dict):
            raise QueryError("edit", "expected an edit object")
        path = relative(edit.get("file"))
        raw = snapshot.files.get(path)
        start, end = edit.get("start"), edit.get("end")
        expect, text = edit.get("expected"), edit.get("text")
        if (raw is None or Path(path).suffix.lower() not in (".prg", ".ch")
                or type(start) is not int or type(end) is not int or not 0 <= start <= end <= len(raw)
                or not isinstance(expect, str) or not isinstance(text, str)):
            raise QueryError("edit", "expected a supported source file and UTF-8 byte interval", file=path)
        if any(i < len(raw) and raw[i] & 0xC0 == 0x80 for i in (start, end)):
            raise QueryError("encoding_boundary", "edit splits a UTF-8 code point", file=path)
        if raw[start:end] != expect.encode("utf-8"):
            raise QueryError("expected_bytes", "snapshot bytes differ from expected", file=path, start=start)
        by_path[path].append((start, end, text.encode("utf-8")))
    result = {}
    for path, edits in by_path.items():
        raw = snapshot.files[path]
        end_before, start_before = -1, -1
        for start, end, _ in sorted(edits):
            if start < end_before or start == start_before:
                raise QueryError("overlap", "edits overlap or share a start offset", file=path, start=start)
            start_before, end_before = start, end
        for start, end, text in sorted(edits, reverse=True):
            raw = raw[:start] + text + raw[end:]
        raw.decode("utf-8")
        result[path] = raw
    return result


class Session:
    def __init__(self, work, storage, variant="B", *, cold=False):
        self.tools = work / ("observed" if variant == "C" else "tools")
        self.storage = storage
        self.snapshots = {}
        self.prefix = secrets.token_hex(6)
        self.count = 0
        self.variant = variant
        self.cold = cold

    def generate(self, request, parent=None, changes=None):
        if len(self.snapshots) >= MAX_SNAPSHOTS:
            raise QueryError("retention", "release a snapshot before opening another")
        key = f"{self.prefix}-S{self.count}"
        self.count += 1
        folder = self.storage / key
        name = parent.profile_name if parent else request.get("profile", "default")
        if not isinstance(name, str) or name not in PROFILES:
            raise QueryError("profile", "unknown profile", available=list(PROFILES))
        try:
            if parent:
                shutil.copytree(parent.folder, folder)
                for path, raw in changes.items():
                    (folder / path).write_bytes(raw)
                profile = relocate(parent.profile, parent.folder, folder)
            else:
                project = (HERE / relative(request.get("project"))).resolve() if not request.get("root") else (
                    Path(request["root"]).resolve(strict=True) / relative(request.get("project"))).resolve()
                if not project.is_file():
                    raise QueryError("missing_project", "HBP not found", file=str(project))
                if (folder.is_relative_to(project.parent)
                        or any(p.is_symlink() for p in project.parent.rglob("*") if ".git" not in p.parts)):
                    raise QueryError("project_boundary", "expected a separate self-contained project without symlinks")
                shutil.copytree(project.parent, folder, ignore=shutil.ignore_patterns(".git", ".hbmk"))
                profile = hp.discover(folder / project.name)
                if profile.exports:
                    raise QueryError("coverage", "explicit HBX inputs are unsupported")
                profile = replace(profile, options=profile.options + PROFILES[name])
            files = {path.relative_to(folder).as_posix(): path.read_bytes()
                     for path in folder.rglob("*") if path.is_file() and ".hbmk" not in path.parts}
            for path, raw in files.items():
                if Path(path).suffix.lower() in (".prg", ".ch", ".hbp"):
                    raw.decode("utf-8")
            units, rebuilt = {}, []
            with tempfile.TemporaryDirectory(dir=self.storage) as temp:
                scratch = Path(temp)
                for module in profile.modules:
                    old = parent.units.get(module) if parent and not self.cold else None
                    if (old and old.valid and not any(e["event"] == "clock" for e in old.events)
                            and all((folder / p).is_file() and sha((folder / p).read_bytes()) == digest
                                    for p, digest in old.inputs.items())):
                        units[module] = old
                    else:
                        rebuilt.append(module)
                        units[module] = analyze_unit(self.tools, folder, module, profile, scratch)
                linked = compiler_rows(self.tools, scratch, units)
            rows = project_view(files, units, linked)
            snapshot = Snapshot(key, folder, name, profile, files, units, rows, rebuilt,
                                parent.id if parent else None)
        except Exception:
            if folder.exists():
                shutil.rmtree(folder)
            raise
        self.snapshots[key] = snapshot
        return snapshot.describe()

    def resolve(self, snapshot, req):
        file = relative(req.get("file"))
        offset = point(snapshot, file, req.get("line"), req.get("byteColumn"))
        raw = snapshot.files[file]
        spelling = next((m for m in re.finditer(rb"[A-Za-z_][A-Za-z_0-9]*", raw)
                         if m.start() <= offset < m.end()), None)
        rows = [snapshot.inspected(r) for r in snapshot.rows
                if contains(r["source"], file, offset)
                or any(contains(p.get("source"), file, offset) for p in r.get("fragments", []))]
        source = dict(file=file, start=spelling.start() if spelling else offset,
                      end=spelling.end() if spelling else offset + 1)
        return dict(source=position(snapshot.files, source),
                    spelling=raw[source["start"]:source["end"]].decode("utf-8", "replace"),
                    totalKnown=len(rows), occurrences=rows, roleCoverage="observed" if rows else "no-role-evidence")

    def references(self, snapshot, req):
        anchor = req.get("declaration", req)
        if not isinstance(anchor, dict) or anchor.get("snapshot", snapshot.id) != snapshot.id:
            raise QueryError("snapshot_mismatch", "declaration belongs to a different snapshot")
        module = anchor.get("module")
        if module is not None:
            module = relative(module)
        if isinstance(anchor.get("source"), dict):
            anchor = anchor["source"]
        file = relative(anchor.get("file"))
        if file not in snapshot.files:
            raise QueryError("missing_file", "file not included in snapshot", file=file)
        definitions = [r for r in snapshot.rows if r["role"] in ("definition", "variable-declaration")
                       and r["source"] and r["source"]["file"] == file
                       and (module is None or module == r["module"])]
        if "line" in anchor or "byteColumn" in anchor:
            offset = point(snapshot, file, anchor.get("line"), anchor.get("byteColumn"))
            definitions = [r for r in definitions if contains(r["source"], file, offset)]
        elif isinstance(anchor.get("name"), str):
            definitions = [r for r in definitions if r["name"] == anchor["name"].upper()]
        else:
            raise QueryError("declaration", "provide a declaration name or a position")
        if len(definitions) != 1:
            raise QueryError("ambiguous_declaration" if definitions else "unknown_declaration",
                             "provide an unambiguous physical declaration position",
                             candidates=[snapshot.anchor(row) for row in definitions])
        target = definitions[0]
        hits = [r for r in snapshot.rows if any(item is target for item in r.get("candidates", []))]
        limit = req.get("limit", 10)
        cursor = req.get("cursor")
        offset = 0
        identity = sha(json.dumps(snapshot.anchor(target), sort_keys=True).encode())[:16]
        prefix = f"{snapshot.id}:{identity}:"
        if cursor is not None:
            if not isinstance(cursor, str) or not cursor.startswith(prefix) or not cursor[len(prefix):].isascii() or not cursor[len(prefix):].isdigit():
                raise QueryError("cursor", "cursor belongs to a different version or declaration")
            offset = int(cursor[len(prefix):])
        if type(limit) is not int or not 1 <= limit <= 100 or not 0 <= offset <= len(hits):
            raise QueryError("page", "expected limit 1..100 and a valid cursor")
        page = hits[offset:offset + limit]
        detail = req.get("detail", False)
        summarize = ("occurrence", "module", "name", "role", "source", "resolution", "emission", "target", "candidates")
        records = [snapshot.inspected(r) for r in page]
        sites = {location_key(r["source"]) for r in hits if r["source"]}
        next_offset = offset + len(page)
        return dict(declaration=snapshot.anchor(target), totalKnown=len(hits),
                    countUnit="observations", mayOverlapUnlocated=any(
                        r.get("relation") == "same-name-source-less-emission-possible" for r in hits),
                    physicalIntervals=len(sites), limit=limit, truncated=next_offset < len(hits),
                    nextCursor=prefix + str(next_offset) if next_offset < len(hits) else None,
                    externalName=target["name"] if target.get("scope") == "public" else None,
                    occurrences=records if detail else [{k: row[k] for k in summarize if k in row}
                                                        for row in records])

    def request(self, req):
        if not isinstance(req, dict) or "id" not in req:
            raise QueryError("request", "expected an object with id")
        op = req.get("op")
        if op == "open":
            return dict(self.generate(req), schema=1, compilerRevision=COMPILER_REVISION, variant=self.variant)
        if op not in ("diagnostics", "update", "release", "resolve", "references"):
            raise QueryError("operation", "unknown operation")
        key = req.get("snapshot")
        if not isinstance(key, str) or key not in self.snapshots:
            raise QueryError("unknown_snapshot", "snapshot is missing, released or from another session")
        snapshot = self.snapshots[key]
        if op == "update":
            return dict(self.generate(req, snapshot, replacements(snapshot, req.get("changes"))),
                        schema=1, compilerRevision=COMPILER_REVISION, variant=self.variant)
        if op == "release":
            shutil.rmtree(snapshot.folder)
            del self.snapshots[key]
            return dict(snapshot=key, profile=snapshot.profile_name, released=True)
        if op == "diagnostics":
            answer = dict(diagnostics=[d for unit in snapshot.units.values() for d in unit.diagnostics],
                          failedModules=[m for m, unit in snapshot.units.items() if not unit.valid],
                          hrb={m: unit.hrb for m, unit in snapshot.units.items()},
                          eventBytes=sum(unit.bytes for unit in snapshot.units.values()))
        elif op == "resolve":
            answer = self.resolve(snapshot, req)
        else:
            answer = self.references(snapshot, req)
        return dict(snapshot=snapshot.id, profile=snapshot.profile_name, valid=snapshot.valid,
                    coverage=dict(modules=list(snapshot.units),
                                  committed=[m for m, unit in snapshot.units.items() if unit.valid]),
                    incomplete=True, limits=LIMITS, **answer)

    def line(self, line):
        request_id = None
        try:
            req = json.loads(line, parse_constant=reject_constant, parse_float=finite_float)
            if isinstance(req, dict):
                request_id = req.get("id")
            response = self.request(req)
            return dict(id=request_id, ok=True, **response)
        except QueryError as error:
            return dict(id=request_id, ok=False,
                        error=dict(code=error.code, message=str(error), **error.details))
        except (ValueError, TypeError, OSError, subprocess.TimeoutExpired) as error:
            return dict(id=request_id, ok=False, error=dict(code="input_or_tool", message=str(error)))


def finite_float(text):
    value = float(text)
    if not math.isfinite(value):
        reject_constant(text)
    return value


def reject_constant(value):
    raise ValueError("invalid JSON constant: " + value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stdio", action="store_true", required=True)
    parser.add_argument("--work", type=Path, default=os.environ.get("HB_SPIKE03_WORK"))
    parser.add_argument("--variant", choices=("B", "C"), default="B")
    args = parser.parse_args()
    if args.work is None:
        parser.error("set HB_SPIKE03_WORK or pass --work (see README)")
    work = configure(args.work)
    with tempfile.TemporaryDirectory(prefix="spike03-session-") as temp:
        session = Session(work, Path(temp), args.variant)
        for line in sys.stdin.buffer:
            print(json.dumps(session.line(line), ensure_ascii=True, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
