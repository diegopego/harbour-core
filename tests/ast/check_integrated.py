"""Exercise a multi-symbol preview and only apply it in disposable copies."""
from pathlib import Path
import shutil
import subprocess
import tempfile
from time import perf_counter

from hbref import preview
from nominal_contracts import ROOT, build

HERE = Path(__file__).parent.resolve()
MODULES = ["main.prg", "cotar.prg", "desconto.prg", "politica.prg", "validate.prg"]
OPS = [("function", "desconto.prg", "Desconto", "CalcularTaxa"),
       ("method", "Politica", "Limitar", "Conferir"),
       ("type", "domain.ch", "Percentual", "Porcentagem")]
HBMK = ROOT / "bin/linux/gcc/hbmk2"


def sample(folder):
    shutil.copytree(HERE / "nominal/ranges", folder)
    shutil.copytree(HERE / "nominal/mixed", folder, dirs_exist_ok=True)
    shutil.copy(HERE / "nominal/nominal.ch", folder)
    domain = folder / "domain.ch"
    domain.write_bytes(domain.read_bytes().replace(b"../nominal.ch", b"nominal.ch"))
    return domain


def execute(folder, mode):
    subprocess.run([HBMK, *MODULES, "-gtstd", mode, "-q0", "-quiet", "-w3", "-es2",
                    "-o" + str(work / "demo")], cwd=folder, timeout=40, check=True)
    return subprocess.check_output([work / "demo"], timeout=5)


def candidate(root, output, ops, modules=MODULES, includes=()):
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    start = perf_counter()
    result, changes = preview(work, root, modules, ops, includes)
    elapsed = round(1000 * (perf_counter() - start), 1)
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    shutil.copytree(root, output)
    for path, data in changes.items():
        (output / path).write_bytes(data)
    print(output.name, elapsed, "ms", result["sites"], "sites", sorted(changes),
          [r["reason"] for r in result["review"]])
    return result


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    root = work / "fixture"
    domain = sample(root)
    baseline = execute(root, "-gc0")
    assert baseline.count(b"erro Percentual") == 4
    report = candidate(root, work / "implicit", OPS)
    assert report["review"] == [dict(reason="break-value-changes", before="Percentual",
                                     after="Porcentagem", operation=2)]
    assert execute(work / "implicit", "-gc0") == baseline.replace(b"Percentual", b"Porcentagem")
    domain.write_bytes(domain.read_bytes().replace(b"TO 100", b"TO 100 ERROR ID Percentual"))
    assert execute(root, "-gc3") == baseline
    result = candidate(root, work / "stable", OPS)
    assert not result["review"] and result["sites"] == 21 and len(result["sha256"]) == 7
    for mode in ("-gc0", "-gc3"):
        assert execute(work / "stable", mode) == baseline
    for ops in ([(*OPS[2][:3], "Temperatura")], [OPS[0], (*OPS[0][:3], "Duplicada")],
                [(*OPS[0][:3], "Cotar")], [(*OPS[1][:3], "Nome Invalido")]):
        try:
            preview(work, root, MODULES, ops)
        except ValueError:
            continue
        raise AssertionError(ops)

    server = work / "server"
    shutil.copytree(ROOT / "contrib/hbhttpd", server, ignore=shutil.ignore_patterns("obj", "lib"))
    dest = work / "library"
    files = ["core.prg", "widgets.prg", "log.prg"]
    ssl = ROOT / "contrib/hbssl"
    changes = candidate(server, dest, [("function", "core.prg", "UHttpdNew", "NovoServidor"),
                                       ("method", "UHttpdLog", "IsOpen", "EstaAberto")],
                        files + ["tests/eshop.prg"], [ssl])
    assert changes["sites"] == 4 and any(r["reason"] == "regenerate-hbx" for r in changes["review"])
    assert b"oServer := NovoServidor()" in (dest / "tests/eshop.prg").read_bytes()

    def exports(folder):
        subprocess.run([HBMK, "-hblib", "-o" + str(work / folder.name / "hbhttpd"),
                        "-hbx=hbhttpd.hbx", "-i" + str(ssl), *files, "-w3", "-es2",
                        "-q0", "-quiet"], cwd=folder, check=True, timeout=60)
        return {line.split()[1].upper() for line in (folder / "hbhttpd.hbx").read_text().splitlines()
                if line.startswith("DYNAMIC ")}

    old, new = exports(server), exports(dest)
    assert old - new == {"UHTTPDNEW"} and new - old == {"NOVOSERVIDOR"}, (old-new, new-old)
    print("OK unchanged source, runtime errors, collisions and generated HBX")
