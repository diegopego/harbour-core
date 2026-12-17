"""Exercise message identity and a deliberately broken edit in a temporary copy."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from messages import Messages, ROOT, build
from selector_plan import plan

MODULES = ("main.prg", "models.prg", "extension.prg")
XHB = ROOT / "contrib/xhb"


def execute(folder, expected):
    for mode in ("-gc0", "-gc3"):
        subprocess.run([ROOT / "bin/linux/gcc/hbmk2", *MODULES, "-i" + str(XHB),
                        "-gtstd", "-w3", "-es2", "-q0", "-quiet", mode],
                       cwd=folder, check=True, timeout=30)
        actual = subprocess.check_output([folder / "main"], cwd=folder, timeout=5).split()
        assert actual == expected.split(), (mode, actual)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    folder = work / "sample"
    shutil.copytree(Path(__file__).with_name("messages"), folder)
    index = Messages(work, folder, MODULES, [XHB])
    report = index.find("Valor")
    assert report["incomplete"] and not report["diagnostics"]
    assert len(report["declarations"]) == 5
    assert len(report["dynamic"]) == 1 and report["dynamic"][0]["receiver"] == "B"
    assert index.members["OUTRA", "_VALOR"]["source"] is None
    assert index.members["ALTERNATIVA", "FVALOR"]["source"] is None
    assert index.find("FValor")["sends"][0]["candidates"] == ["ALTERNATIVA"]
    sends = report["sends"]
    shared = [s for s in sends if s["source"]["file"] == "read.ch"]
    assert len(shared) == 3 and all(s["source"] == shared[0]["source"] for s in shared)
    family = ["DIREITA", "ESPECIAL", "ESQUERDA"]
    assert [s["candidates"] for s in shared] == [family, ["ESPECIAL"], ["DIREITA", "ESQUERDA"]]
    assert any(a["file"] == "read.ch" and a["owners"] == family for a in report["ambiguousOrigins"])
    assert [s["access"] for s in sends if s["receiver"] == "E"] == ["read", "write", "read"]
    assert [s["selector"] for s in sends if s["receiver"] == "E"] == ["VALOR", "_VALOR", "VALOR"]
    assert [s["candidates"] for s in sends if s["via"] == "self"] == [family]
    assert [s["candidates"] for s in sends if s["via"] == "super"] == [["ESQUERDA"]] * 2
    assert [s["candidates"] for s in sends if s["via"] == "qualified"] == [["DIREITA"]]
    assert [s["candidates"] for s in sends if s["via"] == "with"] == [["ESPECIAL"]]
    for key, expected in (("SOLTO", []), ("POL", family), ("OBJ", ["ESPECIAL"]),
                          ("C", ["DIREITA", "ESQUERDA"]), ("D", ["DIREITA", "ESQUERDA"])):
        assert [s["candidates"] for s in sends if s["receiver"] == key] == [expected]
    execute(folder, b"10 30 10 30 10 10 20 10 20 30 4 77 30 30 30 11 20 30")
    src = index.members["ESPECIAL", "VALOR"]["source"]
    path = folder / src["file"]
    data = path.read_bytes()
    a, b = src["start"], src["end"]
    assert data[a:b] == b"Valor"
    path.write_bytes(data[:a] + b"ValorNovo" + data[b:])
    execute(folder, b"10 10 10 10 10 10 20 10 20 10 4 77 10 10 10 11 20 10")
    print("OK dispatch and silent fallback after partial rename (-gc0, -gc3)")
    server = Messages(work, ROOT / "contrib/hbhttpd",
                      ("core.prg", "widgets.prg", "log.prg", "tests/eshop.prg"),
                      [ROOT / "contrib/hbssl"])
    run = server.find("Run")
    assert [d["owner"] for d in run["declarations"]] == ["UHTTPD"]
    assert [(s["receiver"], s["candidates"]) for s in run["sends"]] == [("OSERVER", [])]
    preview = plan(server, ROOT / "contrib/hbhttpd", ["UHttpd"], "Run", "RunServer")
    assert [(e["file"], e["line"]) for e in preview["proposals"]] == [("core.prg", 37)]
    assert [(e["reason"], e.get("symbol"), e.get("receiver")) for e in preview["review"]] == [
        ("separate-implementation", "UHTTPD_RUN", None), ("unresolved", None, "OSERVER")]
    assert preview["review"][0]["source"] is None
    print("OK hbhttpd", len(server.parents), "classes,", len(server.members), "messages")
