"""Exercise explicit apply, rollback, process death and idempotent undo in disposable copies."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

import refactor_journal as journal
from hbref import preview
from nominal_contracts import ROOT, build

HERE = Path(__file__).parent.resolve()
PP = HERE / "ppmatch"
OPS = [("record", "dominio.ch", "Cliente", "Pessoa"),
       ("field", "Cliente", "nome", "apelido"),
       ("variant", "Situacao", "Ativo", "Vigente")]
MODULES = ["main.prg", "descrever.prg", "fabrica.prg"]


def snapshot():
    return {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}


def cli(*args, fail=False):
    p = subprocess.run([sys.executable, "-B", HERE / "hbref.py", root, *args],
                       capture_output=True, timeout=30)
    if fail:
        assert p.returncode and b"preview changed" in p.stderr, p.stderr
    else:
        assert not p.returncode, p.stderr
        return json.loads(p.stdout)


def run(folder, name):
    exe = work / name
    subprocess.run([ROOT / "bin/linux/gcc/hbmk2", *MODULES, "-i" + str(PP),
                    "-gtstd", "-q0", "-quiet", "-w3", "-es2", "-o" + str(exe)],
                   cwd=folder, check=True, timeout=40)
    path = work / (name + ".bin")
    out = subprocess.check_output([exe, "-", path], timeout=10)
    return out, path.read_bytes()


with tempfile.TemporaryDirectory() as temp:
    work = Path(temp).resolve()
    build(work)
    root = work / "test"
    shutil.copytree(PP / "storage", root)
    shutil.copy(PP / "compostos/descrever.prg", root)
    ordinary = run(root, "ordinary")
    header = root / "dominio.ch"
    s = header.read_text().replace("RECORD Cliente( nome, idade )",
                                   "RECORD Cliente AS Cliente( nome AS nome, idade )")
    header.write_text("".join(line for line in s.splitlines(True) if not line.startswith("STORAGE Cliente")))
    header.chmod(0o640)
    original = snapshot()
    assert run(root, "compact") == ordinary
    args = [*MODULES, "-I" + str(PP), "--probe", work / "bindings"]
    for kind, *op in OPS:
        args.extend(["--" + kind, *op])
    report = cli(*args)
    plan = report["planId"]
    assert report["storageVerified"] == [0, 1, 2] and not report["review"]
    assert not (root / ".hbref").exists() and snapshot() == original
    other = root / "main.prg"
    other.write_bytes(original[other.name] + b"\n// changed dependency\n")
    cli(*args, "--apply", plan, fail=True)
    other.write_bytes(original[other.name])
    assert snapshot() == original
    assert cli(*args, "--apply", plan)["applied"] == plan
    assert b"RECORD Pessoa AS Cliente( apelido AS nome, idade )" in header.read_bytes()
    assert header.stat().st_mode & 0o777 == 0o640
    assert run(root, "renamed") == ordinary
    after = snapshot()
    assert len([name for name in original if original[name] != after[name]]) == 3
    header.write_bytes(after[header.name] + b"// manual change\n")
    try:
        journal.undo(root, plan)
    except ValueError as exc:
        assert "independently edited" in str(exc)
    else:
        raise AssertionError("overwrote user edit")
    assert (root / "fabrica.prg").read_bytes() == after["fabrica.prg"]
    header.write_bytes(after[header.name])
    assert cli("--undo", plan)["restored"] == 3 and snapshot() == original
    assert cli("--undo", plan)["restored"] == 0
    print("OK compact record, CLI, stale plan, serialization, permissions and manual edits")

    live, edits = preview(work, root, MODULES, report["operations"], [PP])
    assert plan == live["planId"]
    real = journal.replace

    def interrupt(path, data, expected=None):
        if path == header and data == edits[header.name]:
            if crash:
                os._exit(79)
            raise OSError("simulated write failure")
        real(path, data, expected)

    crash = False
    with patch.object(journal, "replace", interrupt):
        try:
            journal.apply(root, live, edits, plan)
        except OSError as exc:
            assert "simulated" in str(exc)
        else:
            raise AssertionError("failure not reached")
    assert snapshot() == original
    print("OK automatic rollback")
    crash = True
    pid = os.fork()
    if pid == 0:
        journal.replace = interrupt
        journal.apply(root, live, edits, plan)
        os._exit(1)
    assert os.waitpid(pid, 0)[1] == 79 << 8
    assert (root / ".hbref/pending").read_text() == plan
    assert snapshot() != original and snapshot() != after
    blocked = subprocess.run([sys.executable, "-B", HERE / "hbref.py", root, *args],
                             capture_output=True, timeout=10)
    assert blocked.returncode and ("--undo " + plan).encode() in blocked.stderr
    assert cli("--undo", plan)["restored"] == 1
    assert snapshot() == original and run(root, "restored") == ordinary
    print("OK process death after file one, recovery and execution")
