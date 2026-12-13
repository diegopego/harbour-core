"""Read-only preflight for automatic renames. A hint cannot authorize edits."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from bindings import resolve
from dispatch_analysis import inspect_dispatch


def blockers(scan, old, new):
    reasons = []
    for site in scan["sites"]:
        evidence = site.get("atScan", site)
        names = {s["name"].upper() for s in evidence.get("symbols", [])}
        if site.get("candidate"):
            names.add(site["candidate"].upper())
        codes = []
        if old.upper() in names:
            codes.append("possible-old-name")
        if new.upper() in names:
            codes.append("possible-new-name-capture")
        if evidence["status"] in ("invalid-expression", "probe-failed"):
            codes.append("macro-analysis-failed")
        if not codes:
            codes.append("unproven-dispatch")
        reasons.append(dict(codes=codes, site=site))
    if scan["complete"] is not True:
        reasons.append(dict(codes=["incomplete-analysis"]))
    return reasons


def check(modules, defines, includes, old, new):
    root = Path(__file__).resolve().parents[2]
    reports = []
    with tempfile.TemporaryDirectory(dir=root / "tests/ast") as tmp:
        work = Path(tmp)
        for script in ("build-probe.sh", "build-macro.sh"):
            subprocess.run(["sh", "tests/ast/" + script, tmp], cwd=root, check=True,
                           env=dict(os.environ, TMPDIR=tmp), stdout=subprocess.DEVNULL, timeout=180)
        for path in modules:
            module = path.resolve(strict=True)
            if module.suffix.lower() != ".prg" or module.name.startswith("-"):
                raise ValueError("expected a .prg consumer, including for header edits")
            tree = {}
            resolve(work, module.parent, module.name, defines, root / "include",
                    extra=includes, tree=tree)
            scan = inspect_dispatch(tree, work)
            reports.append(dict(module=str(module), blockers=blockers(scan, old, new)))
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("modules", type=Path, nargs="+")
    parser.add_argument("-I", dest="includes", action="append", type=Path, default=[])
    parser.add_argument("-D", dest="defines", action="append", default=[])
    args = parser.parse_args()
    result = dict(old=args.old, new=args.new, decision="blocked", edits=[], defines=args.defines)
    try:
        if not all(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", n) for n in (args.old, args.new)):
            raise ValueError("expected ASCII identifiers")
        folders = [p.resolve(strict=True) for p in args.includes]
        result["modules"] = check(args.modules, args.defines, folders, args.old, args.new)
        # Even a future complete module scan cannot prove project closure.
        result["reason"] = "project-coverage-unverified"
        status = 3
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        result.update(reason="analysis-failed", error=str(exc)[:1024])
        status = 1
    print(json.dumps(result, indent=2))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
