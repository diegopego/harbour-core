"""Test optional source restrictions and a real, separately built object library."""
from pathlib import Path
import shutil
import subprocess
import sys
from module_policy import inventory

work, tools = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parents[2]
folder = work / "functional"
shutil.copytree(root / "tests/ast/functional", folder)
allow = "#pragma ALLOWOBJECTS( ON )\n"


def check(text, flags, errors=(), note=None):
    (folder / "demo.prg").write_text(text)
    obj = folder / "demo.hrb"
    obj.unlink(missing_ok=True)
    p = subprocess.run([tools / "harbour", "demo.prg", "-n", "-q0", "-gh",
                        "-i" + str(root / "include"), *flags], cwd=folder,
                       text=True, capture_output=True, timeout=10)
    log = p.stdout + p.stderr
    assert bool(errors) == bool(p.returncode) == (not obj.exists()), (text, flags, log)
    assert all(code in log for code in errors), (text, flags, log)
    assert ("W0036" in log) == bool(note) and (not note or note in log), (text, flags, log)
    if not errors:
        return obj.read_bytes()


def routine(expr):
    return "FUNCTION Example( o, c )\n   RETURN " + expr + "\n"


def exercise(src, minimum):
    normal = check(src, [])
    assert check(src, ["-kf1", "-w0"], note="-kf" + str(minimum)) == normal
    assert check(src, ["-kf", "-kf0"]) == normal
    assert check(src, ["-kf3", "-kf-"]) == normal
    assert check(allow + src, ["-kf3"]) == check(allow + src, [])
    for level in (2, 3):
        check(src, ["-kf" + str(level)], ("E0081",) if level >= minimum else ())


for expr in ("o:Name", "o:Run()", "o:&c", "::Run()", "QSelf()",
             "Foo( @o:Name )", "__objSendMsg( o, c )", "HB_ExecMsg( c, o )"):
    exercise(routine(expr), 3)
exercise("PROCEDURE Demo( o )\n WITH OBJECT o\n :Run()\n END WITH\n RETURN\n", 3)
for expr in ("__clsNew( c, 0 )", "__clsModMsg( o, c, @Foo() )", "__objAddData( o, c )"):
    exercise(routine(expr), 2)
cls = '#include "hbclass.ch"\nCREATE CLASS Client\n VAR Name\nENDCLASS\n'
exercise(cls, 2)
exercise("#define HB_CLS_NO_DECLARATIONS\n" + cls, 2)
exercise('#include "hbclass.ch"\nPROCEDURE Demo()\n ASSOCIATE CLASS Client WITH TYPE Character\n RETURN\n', 2)
send = routine("o:Run()")
check(send, ["-kf1", "-es2"], ("W0036",), "-kf3")
check(send, ["-kf4"], ("F0035",))
check(allow + "#pragma ALLOWOBJECTS(OFF)\n" + send, ["-kf"], ("E0081",))
check("#pragma ALLOWDYNAMIC(ON)\n" + send, ["-kf"], ("E0081",))
check(allow + routine("Eval( o )"), ["-kf3n2"], ("E0079",))
check(allow + "PROCEDURE Demo()\n PRIVATE x\n RETURN\n", ["-kf3p"], ("E0080",))
check("PROCEDURE Demo()\n" + allow + " RETURN\n", ["-kf"], ("E0024",))
(folder / "other.prg").write_text(send)
check(allow + "PROCEDURE Demo()\n DO other\n RETURN\n", ["-kf"], ("other.prg", "E0081"))
inc = '#include "bridge.ch"\n'
(folder / "bridge.ch").write_text(allow)
check(inc + send, ["-kf"], ("E0024", "E0081"))
(folder / "bridge.ch").write_text("#xcommand RUNJOB <x> => <x>:Run()\n")
exercise(inc + "PROCEDURE Demo( o )\n RUNJOB o\n RETURN\n", 3)
for expr in ('{ "a:b" => { 1, 2 } }', 'Foo( @Bar() )', 'o + c', 'Money()', 'm->c', 'Eval( o )'):
    assert check(inc + routine(expr), ["-kf3"]) == check(inc + routine(expr), [])

main, adapter = folder / "main.prg", folder / "adapter.prg"
report = inventory(work, [main, adapter], (), root / "include", private=True, functional=True)
assert [m["mode"] for m in report["modules"]] == ["ordinary", "manual"], report
assert report["modules"][0]["localCandidates"] and "localCandidates" not in report["modules"][1]
check(adapter.read_text().replace(allow, ""), ["-kf3"], ("E0081",))
# Only rename the demo entry point at build time to avoid two Main symbols.
for args in ([root / "tests/money.prg", "-hblib", "-dMain=MoneyDemo", "-ocash"],
             ["main.prg", "adapter.prg", "libcash.a", "-kf3", "-kn2", "-kp", "-w3", "-es2", "-gtstd", "-oclient"]):
    subprocess.run([tools / "hbmk2", *args, "-q0", "-quiet"], cwd=folder, check=True, timeout=30)
assert subprocess.check_output([folder / "client"], cwd=folder, timeout=10).strip() == b"440"
print("OK functional boundary: policies, includes, module isolation, Money library and adapter")
# Negative control. A wrapper can still leak objects through a plain return.
subprocess.run([tools / "hbmk2", "leak.prg", "wrapper.prg", "libcash.a", "-kf3", "-kn2", "-kp",
                "-w3", "-es2", "-gtstd", "-quiet", "-q0", "-oleak"], cwd=folder, check=True, timeout=30)
assert subprocess.check_output([folder / "leak"], cwd=folder, timeout=10).strip() == b"O O"
print("KNOWN LIMIT: object-valued calls, containers and overloaded operators can cross the facade")
