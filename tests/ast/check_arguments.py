"""Regression checks for the optional declaration checker. Run from the fork root."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from argument_contracts import Messages, build, inspect, policy
from messages import ROOT

HERE = Path(__file__).resolve().parent
BIN = ROOT / "bin/linux/gcc"
MODULES = ("main.prg", "models.prg", "service.prg")


def read():
    return {p.name: p.read_bytes() for p in folder.iterdir() if p.suffix in (".prg", ".ch")}


def write(name, old, new):
    path = folder / name
    data = path.read_text()
    assert data.count(old) == 1
    path.write_text(data.replace(old, new))


def scan():
    return inspect(Messages(work, folder, MODULES))


def hrb():
    result = []
    for module in MODULES:
        subprocess.run([BIN / "harbour", module, "-gh", "-n", "-w3", "-es2", "-q0",
                        "-i" + str(ROOT / "include")], cwd=folder, check=True, timeout=15)
        result.append((folder / Path(module).with_suffix(".hrb")).read_bytes())
    return result


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    folder = work / "arguments"
    shutil.copytree(HERE / "arguments", folder)
    initial, binaries = read(), hrb()
    events = scan()
    assert [(e["call"], e["position"], e["actual"], e["expected"]) for e in events
            if e["status"] == "mismatch"] == [
                ("CONSULTA", 2, "LEITOR", "OUTRO"),
                ("EVAL", 1, "LEITOR", "OUTRO"),
                ("EVAL", 1, "LEITOR", "OUTRO")]
    assert [e.get("block") for e in events if e["status"] == "review"] == ["TROCADO"] * 2
    assert [e["actual"] for e in events if e["status"] == "subclass"] == ["ESPECIAL"]
    assert [policy(events, mode)[1] for mode in ("off", "warn", "error")] == [0, 0, 1]
    assert read() == initial and hrb() == binaries
    for backend in ("-gc0", "-gc3"):
        subprocess.run([BIN / "hbmk2", *MODULES, "-w3", "-es2", "-gtstd", "-q0", "-quiet", backend],
                       cwd=folder, check=True, timeout=30)
        values = subprocess.check_output([folder / "main"], cwd=folder, timeout=5).split()
        assert values == b"20 11 21 30 10 20 10 10 22".split()
    print("OK 3 mismatches accepted by native compiler, unchanged HRBs, both backends")
    write("types.ch", "#endif", "#xtranslate CONFERIR <!x!> => Consulta( 1, <x> )\n#endif")
    write("main.prg", "Consulta( 1, a )", "CONFERIR a")
    write("main.prg", "Consulta( 1, b )", "CONFERIR b")
    calls = [e for e in scan() if e["call"] == "CONSULTA"]
    assert calls[0]["source"] == calls[1]["source"] and calls[0]["source"]["file"] == "types.ch"
    assert [e["status"] for e in calls] == ["mismatch", "same"]
    assert calls[0]["argumentSource"]["file"] == "main.prg"
    assert calls[0]["argumentSource"] != calls[1]["argumentSource"]
    (folder / "types.ch").write_bytes(initial["types.ch"])
    (folder / "main.prg").write_bytes(initial["main.prg"])
    print("OK one .ch call site expanded twice with distinct .prg arguments")
    write("models.prg", "CREATE CLASS Outro", "CREATE CLASS Comum FROM Leitor, Outro\nENDCLASS\n\nCREATE CLASS Outro")
    common = scan()
    assert policy(common, "error")[1] == 0
    assert [e["status"] for e in common].count("review") == 5
    (folder / "models.prg").write_bytes(initial["models.prg"])
    write("main.prg", "Consulta( 1, a )", "Consulta( 1, b )")
    write("main.prg", "Eval( bloco, a )", "Eval( bloco, b )")
    write("main.prg", "x:Ler() }, a )", "x:Ler() }, b )")
    assert policy(scan(), "error")[1] == 0
    write("main.prg", "\n   RETURN", """
   OutStd( Eval( {| a | Consulta( 1, a ) }, b ), hb_eol() )
   OutStd( Consulta( 2, a ), hb_eol() )
   Troca( @bloco )
   RETURN""")
    rows = scan()
    assert [e["status"] for e in rows if e.get("block") == "BLOCO"] == ["review"] * 2
    assert [e["status"] for e in rows if e["call"] == "CONSULTA"][-2:] == ["review", "mismatch"]
    print("OK common descendant, corrected inputs, escaping block and shadowed parameter")
    server = Messages(work, ROOT / "contrib/hbhttpd",
                      ["core.prg", "widgets.prg", "log.prg", "tests/eshop.prg"], [ROOT / "contrib/hbssl"])
    coverage = inspect(server)
    assert len(coverage) == 38 and all(e.get("reason") == "unknown-block" for e in coverage)
    print("OK hbhttpd: 38 Eval calls without a resolved block signature, no blocking diagnosis")
