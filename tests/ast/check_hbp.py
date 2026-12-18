"""Linux/GCC: compare hbmk2 compiler arguments with the indexed HRBs and execute the shop."""
from pathlib import Path
import json
import shlex
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zlib

from nominal_contracts import ROOT, build
from syntax_tree import nodes

HERE = Path(__file__).resolve().parent
BIN = ROOT / "bin/linux/gcc"


def cli(*args, reject=None):
    command = [sys.executable, "-B", HERE / "hbref.py", project, "--probe", work / "bindings",
               "--index", db, *args]
    p = subprocess.run(command, capture_output=True, timeout=90)
    if reject:
        assert p.returncode and reject in p.stderr, (args, p.stderr[-900:])
    else:
        assert p.returncode == 0, (args, p.stderr[-1200:])
        return json.loads(p.stdout)


def compare():
    profile = cli("--profile")
    modules = profile["modules"]
    assert cli("--update")["rebuilt"] == modules
    assert cli("--update")["unchanged"]
    # Replay the original options directly in their original order with the ordinary compiler.
    trace = subprocess.check_output([BIN / "hbmk2", project.name, "-traceonly", "-rebuild"],
                                    cwd=project.parent, text=True)
    line, = [s for s in trace.splitlines() if s.startswith("('") and "/harbour')" in s]
    args = shlex.split(line.split(") ", 1)[1])
    assert [a for a in args if a.endswith(".prg")] == modules
    with sqlite3.connect(db) as connection:
        for module in modules:
            inputs, data = connection.execute("SELECT inputs,payload FROM units WHERE module=?",
                                              (module,)).fetchone()
            out = work / "control.hrb"
            out.unlink(missing_ok=True)
            opts = [a for a in args if a.startswith("-") and not a.startswith("-o")]
            subprocess.run([BIN / "harbour", module, *opts, "-gh", "-q0", "-o" + str(out)],
                           cwd=project.parent, check=True, timeout=20)
            payload = json.loads(zlib.decompress(data))
            assert bytes.fromhex(payload[4]) == out.read_bytes(), module
            if module == "hblog.prg":
                source = (project.parent / module).read_bytes()
                start = source.index(b"LOCAL PARAM") + len(b"LOCAL ")
                assert any(n.get("kind") == "Declaration" and n["name"] == dict(
                    kind="Identifier", value="PARAM",
                    source=dict(file=module, start=start, end=start + 5))
                    for n in nodes(payload[0])), module
            if project.name == "hbtip.hbp":
                assert any(p.endswith("/hbssl.ch") for p in json.loads(inputs)), module
    print(project.name, len(modules), "identical HRBs", profile["options"])
    return profile


def run():
    subprocess.run([BIN / "hbmk2", project.name, "-q0", "-quiet", "-rebuild"],
                   cwd=project.parent, check=True, timeout=60)
    return subprocess.check_output([project.parent / "loja"], timeout=5).split()


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    folder = work / "checkout" / "loja com espacos"
    shutil.copytree(HERE / "ppmatch/projeto", folder, ignore=shutil.ignore_patterns(".hbmk", "loja"))
    for name in ("match.ch", "registro.ch"):
        shutil.copy(HERE / "ppmatch" / name, folder.parent)
    project = folder / "loja.hbp"
    db = work / "loja.sqlite"
    original = run()
    assert original == b"Pedido 42 120 invalido 0".split()
    assert "-dPM_EXPLICIT_FIELDS" in compare()["options"]
    refs = cli("--references", "Emitir")
    assert refs["physicalOrigins"] == 3
    rename = ["--function", "src/fabrica.prg", "Emitir", "CriarPedido",
              "--variant", "Situacao", "Aprovado", "Aceito"]
    report = cli(*rename)
    assert report["sites"] == 7 and report["review"][0]["reason"] == "runtime-tag-changes"
    plan = report["planId"]
    originals = {file: (folder / file).read_bytes() for file in report["sha256"]}
    assert cli(*rename, "--apply", plan)["applied"] == plan
    assert run() == original
    cli("--references", "Emitir", reject=b"changed")
    cli("--update")
    assert cli("--references", "CriarPedido")["physicalOrigins"] == 3
    assert cli("--undo", plan)["restored"] == len(originals) == 5
    assert all((folder / name).read_bytes() == data for name, data in originals.items())
    assert run() == original
    print("OK shop apply, full build, execution, reindex and undo")

    # Same hbp and PRGs, different compile definition from a nested build file.
    project.write_text(project.read_text() + "\nconfig.hbm\n")
    config = folder / "config.hbm"
    config.write_text("-dLOJA_TEST=1\n")
    cli("--update")
    config.write_text("-dLOJA_TEST=2\n")
    cli("--references", "Emitir", reject=b"configuration changed")
    assert len(cli("--update")["rebuilt"]) == 4
    print("OK changed option in HBM")

    project = ROOT / "contrib/hbtip/hbtip.hbp"
    db = work / "tip.sqlite"
    tip = compare()
    assert len(tip["modules"]) == 18 and tip["exports"] == ["hbtip.hbx"]
    assert "-DHBMK_HAS_HBSSL=1" in tip["options"]
    assert cli("--references", "tip_GetEncoder")["physicalOrigins"] == 5
    report = cli("--function", "encoder.prg", "tip_GetEncoder", "tip_ResolveEncoder")
    assert report["sites"] == 5 and report["candidateModules"] == ["encoder.prg", "mail.prg"]
    assert any(r["reason"] == "regenerate-hbx" for r in report["review"])
    print("OK HBX, dependency header and cross-module preview")

    for file, count in (("contrib/hbhttpd/hbhttpd.hbp", 3),
                        ("extras/hbxlsxml/hbxlsxml.hbp", 3),
                        ("extras/httpsrv/uhttpd.hbp", 4),
                        ("contrib/xhb/xhb.hbp", 42)):
        project = ROOT / file
        db = work / (project.name + ".sqlite")
        assert len(compare()["modules"]) == count
