"""Exercise explicit receiver declarations with the normal compiler and the AST probe."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from messages import Messages, ROOT, build
from selector_plan import plan

BIN = ROOT / "bin/linux/gcc"
EXAMPLES = Path(__file__).resolve().with_name("receivers")
HTTP = ROOT / "contrib/hbhttpd"
MODULES = ("core.prg", "widgets.prg", "log.prg", "tests/eshop.prg")
INCLUDES = [ROOT / "contrib/hbssl", ROOT / "include"]


def compile_hrb(folder, module, error=None):
    obj = folder / "out.hrb"
    obj.unlink(missing_ok=True)
    cmd = [BIN / "harbour", module, "-n", "-m", "-w3", "-es2", "-l", "-gh", "-q0",
           "-o" + str(obj), *("-i" + str(p) for p in INCLUDES)]
    result = subprocess.run(cmd, cwd=folder, capture_output=True, timeout=30)
    if error:
        assert result.returncode == 1 and error in result.stdout + result.stderr and not obj.exists(), result
        return None
    assert result.returncode == 0, result
    return obj.read_bytes()


def test(work, out):
    build(work)
    folder = work / "project"
    shutil.copytree(EXAMPLES, folder)
    (folder / "tests").mkdir()
    (folder / "http_api.ch").rename(folder / "tests/http_api.ch")
    for module in MODULES:
        shutil.copy(HTTP / module, folder / module)
    shop = folder / MODULES[-1]
    initial = compile_hrb(folder, MODULES[-1])
    original = shop.read_bytes()
    typed = original.replace(b"LOCAL oServer\n", b"LOCAL oServer AS CLASS UHttpd\n")
    assert typed != original
    shop.write_bytes(typed)
    compile_hrb(folder, MODULES[-1], b"W0025")
    shop.write_bytes(typed.replace(b"PROCEDURE Main()", b'#include "http_api.ch"\nPROCEDURE Main()'))
    assert compile_hrb(folder, MODULES[-1]) == initial
    print("OK DECLARE + AS CLASS, original HRB without lines:", hashlib.sha256(initial).hexdigest())
    for module in MODULES:
        compile_hrb(folder, module)
    index = Messages(work, folder, MODULES, INCLUDES)
    preview = plan(index, folder, ["UHttpd"], "Run", "RunServer")
    assert not preview["review"] and not preview["conflicts"]
    assert sorted((e["file"], e["uses"][0]["role"]) for e in preview["proposals"]) == [
        ("core.prg", "definition"), ("core.prg", "implementation"),
        ("tests/eshop.prg", "send"), ("tests/http_api.ch", "signature")]
    if out:
        (out / "receiver.json").write_text(json.dumps(preview, indent=2) + "\n")
    for e in reversed(preview["proposals"]):
        path = folder / e["file"]
        data = path.read_bytes()
        a, b = e["start"], e["end"]
        assert data[a:b] == b"Run"
        path.write_bytes(data[:a] + e["after"].encode() + data[b:])
    for module in MODULES:
        compile_hrb(folder, module)
    updated = Messages(work, folder, MODULES, INCLUDES)
    assert not updated.find("Run")["sends"]
    inverse = plan(updated, folder, ["UHttpd"], "RunServer", "Run")
    assert len(inverse["proposals"]) == 4 and not inverse["review"] and not inverse["conflicts"]
    if out:
        (out / "inverse.json").write_text(json.dumps(inverse, indent=2) + "\n")
    print("OK 4 sites across 3 files, forward and reverse plans, 4 modules compiled")
    for module in ("scope.prg", "extended.prg", "block.prg"):
        compile_hrb(folder, module)
    for module in ("scope.prg", "extended.prg"):
        bad = (folder / module).read_bytes().replace(b"x AS CLASS UHttpd", b"x AS CLASS Missing")
        (folder / "bad.prg").write_bytes(bad)
        compile_hrb(folder, "bad.prg", b"W0025")
    sample = Messages(work, folder, ["block.prg"], INCLUDES)
    sends = sample.find("Ler")["sends"]
    assert [s["candidates"] for s in sends] == [["LEITOR"], [], ["OUTRO"], ["OUTRO"], ["LEITOR"]]
    for mode in ("-gc0", "-gc3"):
        subprocess.run([BIN / "hbmk2", "block.prg", "-w3", "-es2", "-gtstd", "-q0", "-quiet", mode],
                       cwd=folder, check=True, timeout=30)
        values = subprocess.check_output([folder / "block"], cwd=folder, timeout=5).split()
        assert values == b"10 20 20 21 10 10".split(), values
    print("OK block scope and capture. A different runtime class still overrides the annotation.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        args.out.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(tmp).resolve(), args.out)
