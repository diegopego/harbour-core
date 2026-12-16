"""Compare real project PRGs with their instrumented compiler output on Linux/GCC."""
from pathlib import Path
import json
import re
import shlex
import subprocess
import sys
from bindings import resolve

root = Path(__file__).resolve().parents[2]
work, tools = [Path(x).resolve() for x in sys.argv[1:3]]
projects = ("extras/httpsrv/uhttpd", "contrib/hbdoc/hbdoc", "extras/hbxlsxml/hbxlsxml",
            "contrib/hbhttpd/hbhttpd", "contrib/hbtip/hbtip", "contrib/xhb/xhb",
            "contrib/hbxpp/hbxpp", "contrib/hbmisc/hbmisc", "extras/httpsrv/modules")


def plan(project):
    proc = subprocess.run([tools / "hbmk2", project.name, "-traceonly", "-rebuild"],
                          cwd=project.parent, capture_output=True, check=True, timeout=60)
    command, = [line for line in proc.stdout.decode().splitlines()
                if re.match(r"^\(.*?/harbour'?\) ", line)]
    args = shlex.split(command.split(") ", 1)[1])
    files = [a for a in args if a.lower().endswith(".prg") and not a.startswith("-")]
    options = [a for a in args if a.lower().startswith(("-i", "-u+", "-d", "-k", "-n", "-w", "-es", "-l"))]
    if len(files) < 3:
        raise ValueError((project, files))
    return sorted(files), options


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for item in value:
            yield from walk(item)


def inspect(project, module, options):
    folder = project.parent
    tree = {}
    resolve(work, folder, module, (), root / "include", tools / "harbour", tree=tree,
            options=[*options, "-m", "-p" + str(work) + "/", "-p+"])
    ppo = (work / (Path(module).stem + ".ppo")).read_text(errors="replace")
    classes = re.findall(r"(?im)^\s*_HB_CLASS\s+(\w+)", ppo)
    functions = [m[1] for m in re.finditer(r"(?im)^[ \t]*(?:static\s+)?function\s+(\w+)([^\n]*)", ppo)
                 if not re.search(r"(?i)\blocal\s+Self\s+AS\s+CLASS", m[2])]
    proc = subprocess.run([tools / "harbour", module, *options, "-m", "-q0", "-kn", "-gh",
                           "-o" + str(work / "strict.hrb")], cwd=folder, capture_output=True, timeout=30)
    errors = [s for s in (proc.stdout + proc.stderr).decode(errors="replace").splitlines() if "Error " in s]
    if proc.returncode and not any("E0079" in s for s in errors):
        raise RuntimeError((module, errors))
    # Audit independently of the manifest's warning-as-error setting.
    audit = work / "audit.hrb"
    audit.unlink(missing_ok=True)
    proc = subprocess.run([tools / "harbour", module, *options, "-m", "-q0", "-kn1", "-es0", "-gh",
                           "-o" + str(audit)], cwd=folder, capture_output=True, timeout=30, check=True)
    warnings = [s for s in (proc.stdout + proc.stderr).decode(errors="replace").splitlines() if "W0035" in s]
    if bool(warnings) != bool(errors) or audit.read_bytes() != (work / "trace.hrb").read_bytes():
        raise RuntimeError(("migration mismatch", module, warnings, errors))
    obj = {}
    for level in (1, 2, 3):
        audit.unlink(missing_ok=True)
        proc = subprocess.run([tools / "harbour", module, *options, "-m", "-q0", "-kf" + str(level),
                               "-es0", "-gh", "-o" + str(audit)], cwd=folder, capture_output=True, timeout=30)
        lines = (proc.stdout + proc.stderr).decode(errors="replace").splitlines()
        if level == 1:
            notes = [s for s in lines if "W0036" in s]
            obj["warnings"] = len(notes)
        blocked = level > 1 and any("-kf" + str(n) in s for s in notes for n in range(2, level + 1))
        if bool(proc.returncode) != blocked or (blocked and not any("E0081" in s for s in lines)):
            raise RuntimeError(("object policy mismatch", module, level, lines[:3]))
        if not blocked and audit.read_bytes() != (work / "trace.hrb").read_bytes():
            raise RuntimeError(("object policy changed HRB", module, level))
        if level > 1:
            obj["kf" + str(level)] = "blocked" if blocked else "accepted"
    methods = []
    for node in walk(tree):
        if node.get("kind") != "MethodCall":
            continue
        selector = node["callee"].get("selector", {})
        if selector.get("value") not in ("ADDMETHOD", "ADDINLINE") or not node["arguments"]:
            continue
        first = node["arguments"][0]
        origin = first.get("stringifiedFrom")
        if first["kind"] == "String":
            methods.append(dict(name=first.get("value"), origin=origin,
                                rule=selector.get("source", {}).get("file")))
    if project.stem == "hbhttpd" and module == "core.prg":
        run, = [s for s in methods if s["name"] == "Run"]
        pos = run["origin"]
        assert pos and pos["file"] == module and (folder / module).read_bytes()[pos["start"]:pos["end"]] == b"Run"
        assert Path(run["rule"]).name == "hbclass.ch"
        assert re.search(r'AddMethod\( "Run", @UHttpd_Run\(\)', ppo)
    if project.stem == "hbhttpd" and module == "widgets.prg":
        outputs = [m["origin"] for m in methods if m["name"] == "Output"]
        assert len(outputs) == 2 and all(outputs) and outputs[0] != outputs[1]
    if project.stem == "hbtip" and module == "thtml.prg":
        missing = {m["name"] for m in methods if not m["origin"]}
        assert {"_TEXT", "_attr", "+", "-"} <= missing
    return dict(module=module, classes=classes, functions=functions, methods=methods, errors=errors, warnings=warnings, objects=obj)


report = []
for rel in projects:
    project = root / (rel + ".hbp")
    modules, options = plan(project)
    rows = []
    for module in modules:
        try:
            rows.append(inspect(project, module, options))
        except Exception as exc:
            print(rel, module, type(exc).__name__, str(exc)[:180], file=sys.stderr)
            raise SystemExit(1) from None
    print(rel, len(rows), sum(len(r["classes"]) for r in rows), sum(len(r["functions"]) for r in rows),
          sum(bool(r["errors"]) for r in rows), file=sys.stderr)
    report.append(dict(project=rel + ".hbp", modules=rows))
print(json.dumps(report, indent=2))
