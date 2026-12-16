"""Check primitive return contracts in an implementing PRG and in a native build."""
from pathlib import Path
import shutil
import subprocess
import sys

work, tools = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parents[2]
folder = work / "returns"
shutil.copytree(root / "tests/ast/returns", folder)


def compile_one(text, *flags, error=None, warn=False):
    target = folder / "unit.hrb"
    target.unlink(missing_ok=True)
    (folder / "unit.prg").write_text(text)
    proc = subprocess.run([tools / "harbour", "unit.prg", "-gh", "-n", "-q0", *flags],
                          cwd=folder, capture_output=True, text=True, timeout=10)
    log = proc.stdout + proc.stderr
    assert bool(proc.returncode) == bool(error) == (not target.exists()), (text, flags, log)
    assert not error or error in log, (flags, log)
    assert ("W0037" in log) == warn, (flags, log)
    if target.exists():
        return target.read_bytes()


prefix = '#include "contracts.ch"\nFUNCTION Amount( n )\n   RETURN '
for bad in ('"bad"', '.F.', '0d20261216', 'NIL', '{ 1 }', '{ "x" => n }', '{|| n }', ''):
    source = prefix + bad + '\n'
    plain = compile_one(source)
    assert compile_one(source, "-kt1", "-w0", warn=True) == plain
    assert compile_one(source, "-kt2", "-kt0") == compile_one(source, "-kt", "-kt-") == plain
    for level in ("-w0", "-w3"):
        compile_one(source, "-kt2", level, error="E0082")
compile_one(prefix + '"x"\n', "-kt1", "-es2", error="W0037", warn=True)
compile_one(prefix + '1\n', "-kt3", error="F0035")
compile_one('FUNCTION Amount()\n RETURN "no declaration"\n', "-kt2")
assert b"__HBRETCHECK" in compile_one(prefix + 'n\n', "-kt2")
assert b"__HBRETCHECK" not in compile_one(prefix + '42\n', "-kt2")
compile_one(prefix + '1\nFUNCTION NoContract()\n RETURN "text"\n', "-kt2")
compile_one('#include "contracts.ch"\nFUNCTION Amount( n )\n IF n > 0\n RETURN 42\n ENDIF\n RETURN "bad"\n',
            "-kt2", error="E0082")
# The money library has no requirements on application policies.
def build(*args):
    subprocess.run([tools / "hbmk2", *args, "-q0", "-quiet"], cwd=folder, check=True, timeout=45)


build(root / "tests/money.prg", "-hblib", "-dMain=MoneyDemo", "-ocash")
for level in ("-w0", "-w3"):
    build("main.prg", "adapter.prg", "libcash.a", level, "-es0", "-kt2", "-kf3", "-kn2", "-kp",
          "-gtstd", "-oclient")
    rows = subprocess.check_output([folder / "client"], cwd=folder, timeout=10, text=True).splitlines()
    expected = ["440", "1/1", "ok!20261216", "42"]
    for name, kind, values in (("AMOUNT", "NUMERIC", "OOOCU"), ("ASTEXT", "CHARACTER", "L"),
                               ("ASFLAG", "LOGICAL", "N"), ("ASDAY", "DATE", "C"),
                               ("FALLTHROUGH", "NUMERIC", "U")):
        expected.extend(f"{name}/3098/Expected {kind} return, got ValType {v}" for v in values)
    assert rows == expected, rows
print("OK primitive returns: literal diagnostics, Money, conditional exits, single evaluation, fall-through")
