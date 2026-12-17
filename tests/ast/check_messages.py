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
    for owner, key, prefix, file in (("OUTRA", "_VALOR", "_", "models.prg"),
                                     ("ALTERNATIVA", "FVALOR", "F", "extension.prg")):
        first, second = index.members[owner, key]["fragments"]
        assert first["text"] == prefix and first["source"]["file"].endswith(".ch")
        src = second["source"]
        assert src["file"] == file and (folder / file).read_bytes()[src["start"]:src["end"]] == b"Valor"
    via = plan(index, folder, ["Esquerda"], "ViaSelf", "ViaOrigem")
    assert not via["conflicts"]
    assert len(via["proposals"]) == 5
    other = work / "via"
    shutil.copytree(folder, other)
    for entry in reversed(via["proposals"]):
        path = other / entry["file"]
        data = path.read_bytes()
        a, b = entry["start"], entry["end"]
        assert data[a:b] == b"ViaSelf"
        path.write_bytes(data[:a] + b"ViaOrigem" + data[b:])
    execute(other, b"10 30 10 30 10 10 20 10 20 30 4 77 30 30 30 11 20 30")
    print("OK separate implementation and inherited calls in both backends")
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
    assert [(e["file"], e["line"]) for e in preview["proposals"]] == [
        ("core.prg", 37), ("core.prg", 68)]
    assert [(e["reason"], e.get("receiver")) for e in preview["review"]] == [("unresolved", "OSERVER")]
    body, = preview["bodies"]
    assert body["symbol"] == "UHTTPD_RUN"
    assert [f["text"] for f in body["fragments"]] == ["UHTTPD", "_", "RUN"]
    assert body["fragments"][1]["source"]["file"].endswith("/include/hbclass.ch")
    assert body["fragments"][2]["source"] == run["declarations"][0]["source"]
    assert body["matched"]["start"] == preview["proposals"][1]["start"]
    assert not preview["conflicts"]
    copy = work / "http"
    copy.mkdir()
    core = copy / "core.prg"
    data = (ROOT / "contrib/hbhttpd/core.prg").read_bytes()
    for entry in reversed(preview["proposals"]):
        a, b = entry["start"], entry["end"]
        assert data[a:b] == b"Run"
        data = data[:a] + entry["after"].encode() + data[b:]
    core.write_bytes(data)
    renamed = Messages(work, copy, ["core.prg"], [ROOT / "contrib/hbssl"])
    assert ("UHTTPD", "RUN") not in renamed.members
    assert renamed.members["UHTTPD", "RUNSERVER"]["implementation"] == "UHTTPD_RUNSERVER"
    assert any(fn["name"]["value"] == "UHTTPD_RUNSERVER" for _, fn in renamed.routines)
    assert len(plan(renamed, copy, ["UHttpd"], "RunServer", "Run")["proposals"]) == 2
    # Give every separate body a different name, including homonyms like Paint.
    # This only checks registration and definition linkage, not external callers.
    matrix = work / "matrix"
    matrix.mkdir()
    edits, expected = {}, {}
    for (owner, key), item in sorted(server.members.items()):
        if item["registration"] != "ADDMETHOD":
            continue
        new = "Probe" + str(len(expected)) + key
        result = plan(server, ROOT / "contrib/hbhttpd", [owner], key, new)
        pair = [e for e in result["proposals"] if any(
            u["role"] in ("definition", "implementation") for u in e["uses"])]
        assert len(pair) == 2 and not result["conflicts"]
        for site in pair:
            assert site["file"] == item["module"]
            edits.setdefault(site["file"], []).append((site["start"], site["end"], new))
        expected[owner, new.upper()] = owner + "_" + new.upper()
    assert len(expected) == 26
    for module, replacements in edits.items():
        data = (ROOT / "contrib/hbhttpd" / module).read_bytes()
        assert len({start for start, _, _ in replacements}) == len(replacements)
        for start, end, new in sorted(replacements, reverse=True):
            data = data[:start] + new.encode() + data[end:]
        (matrix / module).write_bytes(data)
    checked = Messages(work, matrix, list(edits), [ROOT / "contrib/hbssl"])
    symbols = {(module, fn["name"]["value"]) for module, fn in checked.routines}
    for key, symbol in expected.items():
        member = checked.members[key]
        assert member["implementation"] == symbol and (member["module"], symbol) in symbols
    print("OK 26 separate method pairs, 52 distinct positions in three temporary modules")
    print("OK hbhttpd", len(server.parents), "classes,", len(server.members), "messages")
