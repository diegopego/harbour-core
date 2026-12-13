"""Print an experimental local binding index for one Harbour source module."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
from bindings import resolve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", type=Path)
    parser.add_argument("-D", dest="defines", action="append", default=[])
    parser.add_argument("-I", dest="includes", type=Path, action="append", default=[])
    parser.add_argument("--dynamic", action="store_true",
                        help="scan dynamic calls and compile known macro text without evaluating it")
    args = parser.parse_args()
    module = args.module.resolve(strict=True)
    if module.suffix.lower() != ".prg" or module.name.startswith("-"):
        parser.error("expected a .prg module")
    root = Path(__file__).resolve().parents[2]
    folders = [p.resolve(strict=True) for p in args.includes]
    with tempfile.TemporaryDirectory(dir=root / "tests/ast") as tmp:
        work = Path(tmp)
        subprocess.run(["sh", "tests/ast/build-probe.sh", tmp], cwd=root,
                       env=dict(os.environ, TMPDIR=tmp), check=True)
        tree = {}
        events = resolve(work, module.parent, module.name, args.defines,
                         root / "include", extra=folders, tree=tree)
        extras = {}
        if args.dynamic:
            from dispatch_analysis import inspect_dispatch
            subprocess.run(["sh", "tests/ast/build-macro.sh", tmp], cwd=root,
                           stdout=subprocess.DEVNULL, check=True)
            extras["dynamic"] = inspect_dispatch(tree, work)
    records = []
    for e in events:
        location = None
        if e.span:
            path, start, end = e.span
            location = dict(file=os.path.relpath(path, module.parent), start=start, end=end)
        records.append(dict(kind=e.kind.decode(), routine=os.fsdecode(e.owner),
                            line=e.line, name=os.fsdecode(e.name), scope=e.scope,
                            slot=e.slot, declarationLine=e.declaration or None,
                            ownerSlot=e.owner_slot or None, source=location))
    print(json.dumps(dict(module=module.name, defines=args.defines,
                          incomplete=True, automaticRename="blocked", ast=tree, events=records, **extras), indent=2))


if __name__ == "__main__":
    main()
