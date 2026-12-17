"""Check PP observations against normal compilation and controlled executions."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from pp_flow import ROOT, build, trace
from syntax_tree import nodes

BIN = ROOT / "bin/linux/gcc"


def execute(name, expected, flags=()):
    subprocess.run([BIN / "hbmk2", name + ".prg", "-gtstd", "-quiet", "-q0", "-w3", "-es2",
                    *("-d" + f for f in flags)], cwd=folder, check=True, timeout=30)
    out = subprocess.check_output([folder / name], cwd=folder, timeout=5)
    assert out.split() == expected.split(), out


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    folder = work / "sample"
    shutil.copytree(Path(__file__).with_name("ppflow"), folder)
    for flags, choice, expected in [((), "Dois", b"1 2 2 3 2 1 2 1"),
                                    (("OUTRO",), "Tres", b"1 3 3 3 3 1 2 1")]:
        report = trace(work, folder, "main.prg", flags)
        events = report["events"]
        uses = [e for e in events if e["file"] == "use.ch" and e["kind"] == "define"]
        assert [e["depth"] for e in uses] == [3, 2]
        assert uses[0]["rule"] == uses[1]["rule"] and uses[0]["use"] == uses[1]["use"]
        assert [e["firstResult"]["text"] for e in uses] == [choice, "Um"]
        assert [e["kind"] for e in events if e["file"] == "use.ch" and e["line"] == 1] == [
            "command", "translate", "define"] * 2
        assert [e["directive"]["text"] for e in events if e["kind"] == "indirect"] == [
            "undef", "define"] * 2
        calls = [n["callee"].get("value") for n in nodes(report["tree"]) if n.get("kind") == "Call"]
        assert [c for c in calls if c not in ("OUTSTD", "HB_EOL")] == [
            "UM", choice.upper(), choice.upper(), "TRES", choice.upper(), "UM", "EVAL", "DEPOIS", "UM"]
        execute("main", expected, flags)
        cross = trace(work, folder, "cross.prg", flags)["events"]
        assert any(e["kind"] == "direct" and e["file"] == "cross.prg" and e["conditions"] == 1
                   and e["directive"]["text"] == "else" and e["inactiveBefore"] == (not flags)
                   for e in cross)
        execute("cross", b"1" if flags else b"2", flags)
    execute("contexts", b"Um() Dois() ALVO() Dois()")
    print("OK repeated includes, substitutions, indirect directives, conditions and PP contexts")

    for flag, code in [("-kn1", b"W0035"), ("-kn2", b"E0079")]:
        proc = subprocess.run([BIN / "harbour", "main.prg", "-gh", "-q0", "-n", "-w0", flag],
                              cwd=folder, capture_output=True, timeout=10)
        assert bool(proc.returncode) == (flag == "-kn2")
        assert code in proc.stdout + proc.stderr
    allow = trace(work, folder, "allow.prg", options=("-kn2",))
    assert any(e["kind"] == "indirect" and e["file"] == "allow.prg" and e["depth"] == 1
               and e["directive"]["file"] == "allow.ch" and e["argument"]["text"] == "ALLOWDYNAMIC"
               for e in allow["events"])
    print("OK macro injected by PP and generated root pragma")

    models = trace(work, ROOT / "tests/ast/messages", "models.prg")
    assert any(e["kind"] == "indirect" and e["argument"]["text"] == "_CLASS_NAME_"
               and e["directive"]["file"].endswith("/hbclass.ch") for e in models["events"])
    # The ordinary compiler's -p+ exposes generated rules and concatenation.
    source = (ROOT / "tests/ast/messages/models.prg").read_bytes()
    for mismatch in (False, True):
        data = source.replace(b"METHOD ViaSelf() CLASS", b"METHOD ViaOutra() CLASS") if mismatch else source
        (folder / "models.prg").write_bytes(data)
        proc = subprocess.run([BIN / "harbour", "models.prg", "-n", "-q0", "-w3", "-gh", "-p+",
                               "-i" + str(ROOT / "include")], cwd=folder, capture_output=True,
                              check=True, timeout=10)
        ppt = (folder / "models.ppt").read_bytes()
        assert b"#xcommand >#xcommand METHOD <type: FUNCTION, PROCEDURE> ViaSelf()" in ppt
        assert (b"W0001" in proc.stdout + proc.stderr) == mismatch
        assert b"(concatenate) >Esquerda_ViaSelf<" in ppt
        assert (b"(concatenate) >Esquerda_ViaOutra<" in ppt) == mismatch
    print("OK generated METHOD rule and declaration mismatch warning")
    for name, count in [("core.prg", 8), ("widgets.prg", 36), ("log.prg", 8), ("tests/eshop.prg", 0)]:
        report = trace(work, ROOT / "contrib/hbhttpd", name, includes=[ROOT / "contrib/hbssl"])
        rules = [e for e in report["events"] if e["kind"] == "indirect"
                 and e["directive"]["text"] == "xcommand" and e["argument"]["text"] == "METHOD"]
        assert len(rules) == count, (name, len(rules))
        print("OK", name, len(rules), "generated METHOD directives, identical HRB")
