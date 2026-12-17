"""Observe the real PP in the same compiler run as the AST. No rule interpreter."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from project_symbols import ROOT, resolve


def build(work):
    subprocess.run(["sh", "tests/ast/build-probe.sh", work, "--pp-flow"], cwd=ROOT, check=True)


def trace(work, project, module, flags=(), includes=(), options=()):
    events, tree, contents = [], {}, {}

    def collect(log, locate):
        def origin(key):
            span = locate(key, None)
            if not span:
                return None
            path, start, end = span
            if path not in contents:
                contents[path] = path.read_bytes()
            return dict(file=os.path.relpath(path, project), start=start, end=end,
                        text=contents[path][start:end].decode("utf8", "replace"))

        for row in log.splitlines():
            if row.startswith(b"ppflow\t"):
                _, kind, depth, level, mask, line, first, second, result, file = row.split(b"\t", 9)
                event = dict(kind=kind.decode(), file=os.fsdecode(file), line=int(line),
                             depth=int(depth), conditions=int(level), inactiveBefore=int(mask) != 0)
                if kind in (b"direct", b"indirect"):
                    event.update(directive=origin(first), argument=origin(second))
                elif kind in (b"define", b"translate", b"command"):
                    event.update(rule=origin(first), use=origin(second), firstResult=origin(result))
                events.append(event)

    resolve(work, project, module, flags, ROOT / "include", ROOT / "bin/linux/gcc/harbour",
            extra=includes, tree=tree, options=("-n", "-m", "-w0", *options), pp_flow=collect)
    if not events:
        raise RuntimeError("missing PP trace")
    return dict(module=module, defines=flags, events=events, tree=tree)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("module")
    parser.add_argument("-D", action="append", default=[])
    parser.add_argument("-I", action="append", type=Path, default=[])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        build(work)
        print(json.dumps(trace(work, args.project.resolve(), args.module, args.D,
                               [p.resolve() for p in args.I]), indent=2))
