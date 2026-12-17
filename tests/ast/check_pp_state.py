"""A call stored by the PP can be emitted repeatedly from one physical spelling."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from project_symbols import Project, ROOT, build

HERE = Path(__file__).resolve().parent
MODULES = ("main.prg", "precos.prg")
PROFILES = ((), ("COM_TAXA",))


def run(folder, flags, expected):
    for mode in ("-gc0", "-gc3"):
        subprocess.run([ROOT / "bin/linux/gcc/hbmk2", *MODULES, "-gtstd", "-w3", "-es2",
                        "-quiet", "-q0", "-m", mode, *("-d" + f for f in flags)],
                       cwd=folder, timeout=30, check=True)
        actual = subprocess.check_output([folder / "main"], cwd=folder, timeout=5).split()
        if actual != expected.split():
            raise RuntimeError((mode, flags, actual))


def check_sites(index, name):
    info = index.find("precos.prg", name)
    sites = {item["source"]["file"]: item["uses"] for item in info["bySource"]}
    if info["physicalOrigins"] != 2 or set(sites) != {"precos.prg", "total.ch"}:
        raise RuntimeError(info)
    calls = [dict(module="main.prg", defines=flags, role="call", count=n)
             for flags, n in zip(PROFILES, (2, 3))]
    if sites["total.ch"] != calls or len(info["references"]) != 7:
        raise RuntimeError(info)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    source = HERE / "ppstate"
    index = Project(work, source, MODULES, PROFILES)
    check_sites(index, "Frete")
    edits = index.preview("precos.prg", "Frete", "CustoFrete")
    if set(edits) != {"total.ch", "precos.prg"}:
        raise RuntimeError(edits.keys())
    for file, data in edits.items():
        if data != (source / file).read_bytes().replace(b"Frete", b"CustoFrete", 1):
            raise RuntimeError(file)
    for name in ("Frete", "CustoFrete"):
        folder = shutil.copytree(source, work / name)
        if name == "CustoFrete":
            for file, data in edits.items():
                (folder / file).write_bytes(data)
            check_sites(Project(work, folder, MODULES, PROFILES), name)
        run(folder, (), b"115 110")
        run(folder, ("COM_TAXA",), b"115 122 117")
    print("OK two physical changes preserve both profiles, five calls across profiles")

    # Demonstrate the failure mode of a preview restricted to the default build.
    partial = Project(work, source, MODULES, ((),))
    changes = partial.preview("precos.prg", "Frete", "Transporte")
    unsafe = shutil.copytree(source, work / "partial")
    for file, data in changes.items():
        (unsafe / file).write_bytes(data)
    run(unsafe, (), b"115 110")
    run(unsafe, ("COM_TAXA",), b"107 114 109")
    try:
        index.preview("precos.prg", "Frete", "Transporte")
    except ValueError as exc:
        if "changes HRB" not in str(exc) or "COM_TAXA" not in str(exc):
            raise
    else:
        raise RuntimeError("missed the conditional alias")
    print("OK COM_TAXA detected the silent redirect to Taxa")
