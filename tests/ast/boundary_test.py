"""Module policy and a stable public interface, including an embedded compiler."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

from module_policy import inventory

work, tools = (Path(p).resolve() for p in sys.argv[1:])
src = Path(__file__).with_name("boundary")
project = work / "boundary"
shutil.copytree(src, project)
main, pricing, adapter = [project / name for name in ("main.prg", "pricing.prg", "adapter.prg")]
header = project / "services.ch"
modules = [main, pricing, adapter]


def scan(*defines):
    return inventory(work, modules, defines, src.parents[2] / "include", private=True)


def run():
    subprocess.run([tools / "hbmk2", *(m.name for m in modules), "-knp", "-gtstd", "-q0",
                    "-quiet", "-oexample"], cwd=project, check=True, timeout=30)
    return subprocess.check_output([project / "example"], cwd=project, timeout=10).split()


def run_shared():
    # Build one library without a second VM. Both targets enforce the same policy.
    mk = tools / "hbmk2"
    for target in ("isolated.hbp", "application.hbp"):
        subprocess.run([mk, target, "-q0", "-quiet"], cwd=project, timeout=30, check=True)
    lib = tools.parents[2] / "lib" / tools.parent.name / tools.name
    env = dict(os.environ, LD_LIBRARY_PATH=os.pathsep.join((str(project), str(lib))))
    return subprocess.check_output([project / "application"], cwd=project, env=env, timeout=10).split()


# A received block must not be evaluated outside the adapter.
original = main.read_bytes()
main.write_text("PROCEDURE Main( b )\n   OutStd( Eval( b, 7, 3 ) )\n   RETURN\n")
rejected, _, authorized = scan()["modules"]
assert rejected["mode"] == "invalid" and authorized["mode"] == "manual"
assert any("E0079" in d and "EVAL" in d for d in rejected["diagnostics"])
main.write_bytes(original)
report = scan()
ordinary, service, manual = report["modules"]
assert [m["mode"] for m in report["modules"]] == ["ordinary", "ordinary", "manual"]
assert manual["allowDynamic"] and "localCandidates" not in manual
assert report["includes"] == [dict(file=str(header), consumers=sorted([str(main), str(adapter)]),
                                   manualConsumers=[str(adapter)])]
assert run() == [b"14", b"14", b"21", b"U"]

if sys.platform.startswith("linux") and (tools.parents[2] / "lib" / tools.parent.name / tools.name / "libharbour.so").exists():
    assert run_shared() == [b"14", b"14", b"21", b"U"]
    print("OK shared library: concatenated block, two arguments, one Harbour VM")

# Exercise a compiler-selected local and a known internal function in this fixture.
rate, = [e for e in service["localCandidates"] if e["name"] == "NRATE"]
raw = pricing.read_bytes()
assert len(rate["spans"]) == 2
for start, end in reversed(rate["spans"]):
    assert raw[start:end] == b"nRate"
    raw = raw[:start] + b"nFactor" + raw[end:]
pricing.write_bytes(raw.replace(b"NetPrice", b"CalculatePrice"))
assert run() == [b"14", b"14", b"21", b"U"]
assert adapter.read_bytes() == (src / adapter.name).read_bytes()
assert header.read_bytes() == (src / header.name).read_bytes()

# Changing the public interface still compiles, but breaks the dynamic caller.
pricing.write_bytes(pricing.read_bytes().replace(b"ApiPrice", b"ChangedPrice"))
main.write_text("""PROCEDURE Main()
   LOCAL err
   BEGIN SEQUENCE WITH {|e| Break(e) }
      OutStd( RunService( "PRICE", 7 ) )
   RECOVER USING err
      OutStd( err:subCode, hb_eol() )
   END SEQUENCE
   RETURN
""")
assert run() == [b"1001"]

# Read the actual preprocessor outcome. Inactive pragmas must not grant permission.
adapter.write_text("#ifdef LEGACY\n#pragma ALLOWDYNAMIC(ON)\n#endif\n" +
                   adapter.read_text().split("\n", 1)[1])
record = scan()["modules"][-1]
assert record["mode"] == "invalid" and "localCandidates" not in record
assert any("E0079" in d and "HB_COMPILEFROMBUF" in d for d in record["diagnostics"])
assert scan("LEGACY")["modules"][-1]["mode"] == "manual"
adapter.write_text("#pragma ALLOWPRIVATE(ON)\nPROCEDURE Legacy()\n PRIVATE x\n RETURN\n")
assert scan()["modules"][-1]["mode"] == "manual"
print("OK module inventory, shared header, stable service key, internal rename and public break")
