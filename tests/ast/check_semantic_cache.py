"""Reparse dependencies, then resolve messages and nominal contracts project-wide."""
from pathlib import Path
import shutil
import tempfile

from messages import Messages, ROOT
from nominal_contracts import build, inspect
from project_symbols import ModuleCache

HERE = Path(__file__).resolve().parent


def compare(scan, expected):
    warm = scan(cache)
    assert sorted(k[-1] for k in cache.rebuilt) == sorted(expected), cache.rebuilt
    assert warm == scan(None)
    print("OK", expected)
    return warm


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    cache = ModuleCache()
    root = work / "messages"
    shutil.copytree(HERE / "messages", root)
    modules = ["main.prg", "models.prg", "extension.prg"]

    def methods(session):
        index = Messages(work, root, modules, [ROOT / "contrib/xhb"], cache=session)
        return [index.find(s) for s in ("Valor", "ViaSelf", "FValor")]

    baseline = compare(methods, modules)
    assert baseline == compare(methods, [])
    header = root / "read.ch"
    header.write_text(header.read_text().replace(":Valor()", ":ViaSelf()"))
    changed = compare(methods, ["main.prg"])
    assert changed != baseline
    model = root / "models.prg"
    model.write_text(model.read_text().replace("Especial FROM Esquerda", "Especial FROM Direita"))
    assert compare(methods, ["models.prg"]) != changed

    root = work / "ranges"
    shutil.copytree(HERE / "nominal/ranges", root)
    shutil.copy(HERE / "nominal/nominal.ch", work)
    modules = ["main.prg", "cotar.prg", "desconto.prg", "validate.prg"]

    def contracts(session):
        return inspect(work, root, modules, cache=session)

    assert not compare(contracts, modules)["issues"]
    assert not compare(contracts, [])["issues"]
    header = root / "domain.ch"
    header.write_text(header.read_text().replace("0 TO 100", "0 TO 99"))
    assert [i["reason"] for i in compare(contracts, modules[:3])["issues"]] == ["outside-range"]
    main = root / "main.prg"
    main.write_text(main.read_text().replace("Percentual( 100 )", "Percentual( 99 )"))
    assert not compare(contracts, ["main.prg"])["issues"]

    root = work / "hbhttpd"
    shutil.copytree(ROOT / "contrib/hbhttpd", root, ignore=shutil.ignore_patterns("lib", "obj"))
    modules = ["core.prg", "log.prg", "widgets.prg"]

    def server(session):
        index = Messages(work, root, modules, [ROOT / "contrib/hbssl"], cache=session)
        return {s: index.find(s) for s in ("New", "Add", "WriteEntry", "IsOpen")}

    original = compare(server, modules)
    assert compare(server, []) == original
    log = root / "log.prg"
    log.write_bytes(log.read_bytes().replace(b"METHOD Add(", b"METHOD WriteEntry("))
    after = compare(server, ["log.prg"])
    assert after["WriteEntry"]["declarations"] and after["Add"] != original["Add"]
