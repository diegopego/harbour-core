"""Check static declaration diagnostics and native -kt timestamp contracts on Linux."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from messages import ROOT, Messages, build, nodes
from primitive_contracts import report

BIN = ROOT / "bin/linux/gcc"
SOURCE = Path(__file__).resolve().with_name("primitives")


def compile_one(module, *flags, error=None):
    out = folder / "test.hrb"
    out.unlink(missing_ok=True)
    cmd = [BIN / "harbour", module, "-n", "-gh", "-q0", "-w3", "-es2", "-otest.hrb",
           "-i" + str(ROOT / "include"), *flags]
    proc = subprocess.run(cmd, cwd=folder, capture_output=True, timeout=15)
    if error:
        assert proc.returncode == 1 and not out.exists() and error in proc.stdout + proc.stderr, proc
    else:
        proc.check_returncode()
        return out.read_bytes()


def run(modules, *options):
    subprocess.run([BIN / "hbmk2", *modules, "-gtstd", "-w3", "-es2", "-q0", "-quiet", *options],
                   cwd=folder, check=True, timeout=40)
    return subprocess.check_output([folder / Path(modules[0]).stem], cwd=folder, timeout=5).split()


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    folder = work / "sample"
    shutil.copytree(SOURCE, folder)
    modules = ["main.prg", "service.prg"]
    before = [compile_one(m) for m in modules]
    index = Messages(work, folder, modules)
    assert [report(index, folder, level)[1] for level in ("off", "warn", "error")] == [0, 0, 1]
    rows = report(index, folder, "warn")[0]["events"]
    assert [(r["kind"], r["line"]) for r in rows if r["status"] == "mismatch"] == [
        ("initializer", 4), ("argument", 10), ("argument", 10), ("assignment", 12),
        ("assignment", 13), ("assignment", 15), ("assignment", 16), ("return", 5)]
    assert [r["status"] for r in rows if r.get("call") == "TOTAL"] == ["mismatch", "same"]
    assert all(r["source"]["file"] == "contracts.ch" for r in rows if r.get("call") == "TOTAL")
    assert before == [compile_one(m) for m in modules]
    for mode in ("-gc0", "-gc3"):
        assert run(modules, mode) == b"texto invalido 5 abc .F. 20261217 42 0".split()
        assert run(["timecheck.prg"], mode, "-kt2") == (
            b"T D 3098 Expected TIMESTAMP return, got ValType D 3098 Expected DATE return, got ValType T").split()
    print("OK 8 mismatches, .ch expansion, identical HRBs and both backends")
    compile_one("service.prg", "-kt1", error=b"W0037")
    compile_one("service.prg", "-kt2", error=b"E0082")
    for annotation in ("DATE", "DATETIME", "TIMESTAMP", "TIME", "TIMESTAM"):
        for literal in ("0d20261217", 't"2026-12-17 12:00:00"'):
            (folder / "test.prg").write_text(
                f"DECLARE Momento() AS {annotation}\nFUNCTION Momento()\n   RETURN {literal}\n")
            invalid = (annotation == "DATE") != literal.startswith("0d")
            plain = compile_one("test.prg")
            checked = compile_one("test.prg", "-kt2", error=b"E0082" if invalid else None)
            if not invalid:
                assert checked == plain
            ast = Messages(work, folder, ["test.prg"])
            assert report(ast, folder, "error")[1] == int(invalid)
    print("OK DATE vs DATETIME/TIMESTAMP, static errors and runtime 3098 in both directions")
    (folder / "test.prg").write_text("""FUNCTION Example( x )
   LOCAL h AS HASH := {=>}
   LOCAL s AS STRING := "texto"
   LOCAL n AS NUMERIC := NIL
   LOCAL b := {| n | n := "local" }
   n := x
   n += 2
   RETURN { h, s, n, b }
""")
    ast = Messages(work, folder, ["test.prg"])
    assert any(t.get("spelling") == "HASH" for t in nodes(ast.routines[0][1]))
    data, status = report(ast, folder, "error")
    assert not status and data["reviews"] == 3, data
    print("OK untyped values, NIL, compound assignment, alias and block shadowing")
