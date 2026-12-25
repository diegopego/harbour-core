"""Index native keyword occurrences and follow explicit identity edges."""
from collections import Counter
import hashlib
import os
from pathlib import Path

KEYWORD = 21  # HB_PP_TOKEN_KEYWORD em include/hbpp.h


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def projection(tokens):
    return [[seq, kind, word.hex()] for seq, kind, word in tokens if kind == KEYWORD]


class Sources:
    def __init__(self, directory, boundary):
        self.directory = directory
        self.boundary = boundary
        self.paths = {}
        self.content = {}
        self.files = {}

    def read(self, name):
        if name not in self.paths:
            actual = (self.directory / name).resolve()
            path = None
            if actual.is_relative_to(self.boundary) and actual.is_file():
                path = actual.relative_to(self.boundary).as_posix()
                if path not in self.content:
                    data = self.content[path] = actual.read_bytes()
                    self.files[path] = {"sha256": sha256(data), "bytes": len(data)}
            self.paths[name] = path
        path = self.paths[name]
        return (path, self.content[path]) if path is not None else (None, None)


def collect(context, observed, events, tokens, trace_type, directory, boundary, *, memory):
    """Use only the public flow and origin events from the same execution."""
    rows = tokens(observed["tsv"])
    trace = trace_type(events, len(rows))
    sources = Sources(directory, boundary)
    if not memory:
        sources.read(context["unit"])
        for line in observed["tsv"].splitlines():
            if line.startswith(b"include\t"):
                sources.read(os.fsdecode(bytes.fromhex(line.split(b"\t")[1].decode())))

    physical = {}
    for token, (file, start, end) in trace.physical.items():
        path, data = sources.read(file)
        if data is not None and 0 <= start < end <= len(data):
            physical[token] = (path, start, end)

    records = []
    for seq, kind, word in rows:
        if kind != KEYWORD:
            continue
        token = root = trace.outputs[seq]
        chain = []
        while root in trace.parents:
            edge = trace.parents[root]
            chain.append(edge)
            root = edge["from"]
        origin = None
        if memory:
            reason = "entrada_em_memoria"
        elif root in physical:
            path, start, end = physical[root]
            if sources.content[path][start:end] == word:
                origin = {"path": path, "sha256": sources.files[path]["sha256"],
                          "range": [start, end]}
                reason = None
            else:
                reason = "bytes_da_raiz_divergentes"
        elif root in trace.physical:
            reason = "intervalo_fisico_indisponivel"
        else:
            reason = "raiz_sem_coordenada_fisica" if root else "sem_identidade_no_retorno"

        records.append({"seq": seq, "type": kind, "hex": word.hex(),
                        "value": word.decode("utf-8", errors="backslashreplace"),
                        "origin": origin, "reason": reason,
                        "identity": {"output": token, "root": root, "edges": chain[::-1]}})

    input_ranges = {}
    for path, start, end in sorted(set(physical.values())):
        input_ranges.setdefault(path, []).append([start, end])
    reasons = Counter(row["reason"] for row in records if row["reason"])
    files = {} if memory else sources.files
    revision = {path: meta["sha256"] for path, meta in sorted(files.items())}
    return {**context, "revision": sha256(repr(revision).encode()) if not memory else context["buffer_sha256"],
            "files": files, "status": observed["status"], "input_kind": "buffer" if memory else "file",
            "input_ranges": input_ranges, "records": records, "public_token_count": len(rows),
            "reasons": dict(reasons), "event_bytes": len(events), "event_sha256": sha256(events),
            "rewritten_ids": trace.rewritten}


def compare(records, native):
    indexed = [[row["seq"], row["type"], row["hex"]] for row in records]
    have, want = Counter(map(tuple, indexed)), Counter(map(tuple, native))
    return {"native": len(native), "indexed": len(indexed),
            "missing": sum((want - have).values()), "extra": sum((have - want).values()),
            "duplicate_sequences": len(indexed) - len({row[0] for row in indexed}),
            "same_sequence": indexed == native}
