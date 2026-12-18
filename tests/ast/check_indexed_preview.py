"""Exercise lexical identity, cold/warm previews, stale snapshots and captures."""
from pathlib import Path
import shutil
import subprocess
import tempfile
from time import perf_counter

from disk_index import StaleIndex
from hbref import preview
from nominal_contracts import ROOT, build
from reopen import update

HERE = Path(__file__).parent.resolve()


def verify(ops):
    times = []
    for database in (None, db):
        start = perf_counter()
        report, edits = preview(work, root, modules, ops, includes, database)
        times.append(round(1000 * (perf_counter() - start), 1))
        assert report.pop("indexed") == bool(database)
        if not database:
            baseline = report, edits
        else:
            assert (report, edits) == baseline
    print(root.name, "live/indexed ms", times, "sites", report["sites"], report["candidateModules"])
    return report, edits


def execute(folder, mode):
    subprocess.run([ROOT / "bin/linux/gcc/hbmk2", *modules, "-gtstd", mode, "-q0", "-quiet",
                    "-m", "-o" + str(work / "app")], cwd=folder, timeout=45, check=True)
    return subprocess.check_output([work / "app"], timeout=5)


def compare_run(edits):
    candidate = work / (root.name + "-after")
    shutil.copytree(root, candidate)
    for file, data in edits.items():
        (candidate / file).write_bytes(data)
    original = execute(root, "-gc0")
    assert execute(candidate, "-gc0") == execute(candidate, "-gc3") == original
    return original


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    root = work / "symbols"
    shutil.copytree(HERE / "symbols", root)
    modules = ["main.prg", "public.prg", "store.prg", "class.prg"]
    db, includes = work / "symbols.db", []
    main = root / "main.prg"
    main.write_bytes(main.read_bytes().replace(b"   LOCAL f :=", b"   LOCAL outro := {| n | n + 10 }\n   LOCAL f :=")
                     .replace(b"   DO Exibir", b"   OutStd( Eval( outro, 1 ), hb_eol() )\n   DO Exibir"))
    update(db, work, root, modules)
    local = ("local", ("main.prg", "Main"), "n", "quantidade")
    report, edits = verify([local])
    assert report["candidateModules"] == ["main.prg"]
    assert b"{|| Dobrar( quantidade ) }" in edits["main.prg"]
    assert b"{| n | n + 10 }" in edits["main.prg"] and b"FUNCTION Par( n )" in edits["main.prg"]
    ops = [local, ("parameter", ("public.prg", "Dobrar"), "n", "valor"),
           ("function", "public.prg", "Dobrar", "Duplicar")]
    report, edits = verify(ops)
    assert b"FUNCTION Duplicar( valor )" in edits["public.prg"]
    assert b"FUNCTION Preco( n )" in edits["public.prg"]
    assert b"DECLARE Duplicar( n AS NUMERIC )" in edits["main.prg"]
    assert b"11" in compare_run(edits)
    for kind, new, message in (("parameter", "total", "wrong lexical"), ("local", "b", "occupied")):
        try:
            preview(work, root, modules, [(kind, local[1], "n", new)], database=db)
        except ValueError as exc:
            assert message in str(exc), exc
        else:
            raise AssertionError(new)
    original = main.read_bytes()
    main.write_bytes(original.replace(b"{|| Dobrar( n ) }", b"{| limite | Dobrar( n ) + limite }"))
    try:
        preview(work, root, modules, [("local", local[1], "n", "limite")])
    except ValueError as exc:
        assert "bytecode" in str(exc) or "occupied" in str(exc), exc
    else:
        raise AssertionError("captured local would become a block parameter")
    main.write_bytes(original)
    for p in (main, root / "calls.ch"):
        data = p.read_bytes()
        p.write_bytes(b"// shifted\n" + data)
        try:
            preview(work, root, modules, ops, database=db)
        except StaleIndex:
            pass
        else:
            raise AssertionError("stale preview")
        p.write_bytes(data)
    header = root / "calls.ch"
    header.write_bytes(header.read_bytes() + b"\n// changed\n")
    assert sorted(update(db, work, root, modules)["rebuilt"]) == ["main.prg", "store.prg"]
    verify(ops)

    root, db = work / "mixed", work / "mixed.db"
    shutil.copytree(HERE / "nominal/ranges", root)
    shutil.copytree(HERE / "nominal/mixed", root, dirs_exist_ok=True)
    shutil.copy(HERE / "nominal/nominal.ch", root)
    domain = root / "domain.ch"
    domain.write_bytes(domain.read_bytes().replace(b"../nominal.ch", b"nominal.ch")
                       .replace(b"TO 100", b"TO 100 ERROR ID Percentual"))
    modules = ["main.prg", "cotar.prg", "desconto.prg", "politica.prg", "validate.prg"]
    update(db, work, root, modules)
    report, edits = verify([("function", "desconto.prg", "Desconto", "CalcularTaxa"),
                            ("method", "Politica", "Limitar", "Conferir"),
                            ("type", "domain.ch", "Percentual", "Porcentagem"),
                            ("local", ("desconto.prg", "Desconto"), "valor", "baseTaxa"),
                            ("parameter", ("politica.prg", "Politica_Limitar"), "n", "valorTaxa"),
                            ("parameter", ("desconto.prg", "Desconto"), "taxa", "taxaRecebida")])
    assert report["sites"] == 27 and len(edits) == 7 and not report["review"]
    assert compare_run(edits).count(b"erro Percentual") == 4

    root, db = ROOT / "contrib/hbhttpd", work / "server.db"
    modules = ["core.prg", "widgets.prg", "log.prg", "tests/eshop.prg"]
    includes = [ROOT / "contrib/hbssl"]
    update(db, work, root, modules, includes)
    report, edits = verify([("parameter", ("core.prg", "IPAddr2Num"), "cIP", "cEndereco"),
                            ("local", ("core.prg", "IPAddr2Num"), "aA", "aPartes")])
    assert report["candidateModules"] == ["core.prg"] and set(edits) == {"core.prg"}
    print("OK lexical HRBs, captures, stale inputs, runtime and hbhttpd")
