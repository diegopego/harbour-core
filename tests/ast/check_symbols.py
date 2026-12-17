"""Compile and execute isolated routine renames, never editing repository sources."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from project_symbols import ROOT, Project, build

HERE = Path(__file__).resolve().parent
MODULES = ("main.prg", "store.prg", "public.prg", "class.prg")
PROFILES = ((), ("LOCAL_CALL",))


def check(ok, evidence):
    if not ok:
        raise RuntimeError(evidence)


def refused(index, module, name, new, reason):
    try:
        index.preview(module, name, new)
    except ValueError as e:
        check(reason in str(e), e)
    else:
        raise AssertionError((name, new))


def execute(folder, profiles):
    for flags in profiles:
        for mode in ("-gc0", "-gc3"):
            subprocess.run([ROOT / "bin/linux/gcc/hbmk2", *MODULES, "-gtstd", "-q0", "-quiet",
                            "-m", mode, *("-d" + f for f in flags)], cwd=folder, check=True, timeout=30)
            out = subprocess.check_output([folder / "main"], cwd=folder, timeout=5).split()
            expected = b"6 6 103 103 32 .T. 6 6 Dobrar" if flags else b"6 6 203 103 222 .T. 6 6 Dobrar"
            check(out == expected.split(), out)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    build(work)
    folder = work / "sample"
    shutil.copytree(HERE / "symbols", folder)
    both = Project(work, folder, MODULES, PROFILES)
    one = Project(work, folder, MODULES, ((),))
    execute(folder, PROFILES)

    def exercise(index, module, name, new, profiles):
        changed = index.preview(module, name, new)
        with tempfile.TemporaryDirectory(dir=work) as copy:
            target = Path(copy)
            shutil.copytree(HERE / "symbols", target, dirs_exist_ok=True)
            for path, data in changed.items():
                (target / path).write_bytes(data)
            after = Project(work, target, MODULES, profiles)
            before_refs = index.find(module, name)["references"]
            after_refs = after.find(module, new)["references"]
            def roles(items):
                return [(r["module"], r["defines"], r["role"]) for r in items]
            check(roles(before_refs) == roles(after_refs), new)
            execute(target, profiles)
        print("OK", name, sorted(changed))
        return changed

    double = both.find("public.prg", "Dobrar")
    check(double["physicalOrigins"] == 6 and len(double["references"]) == 12, double)
    check({r["role"] for r in double["references"]} ==
          {"definition", "signature", "address", "call"}, double)
    changes = exercise(both, "public.prg", "Dobrar", "DuplicarValor", PROFILES)
    check(set(changes) == {"public.prg", "calls.ch", "main.prg"}, changes.keys())
    check(b'"Dobrar"' in changes["public.prg"], "ordinary string changed")
    exercise(both, "public.prg", "Exibir", "MostrarValor", PROFILES)
    exercise(both, "main.prg", "Par", "NumeroPar", PROFILES)
    exercise(one, "store.prg", "Preco", "PrecoInterno", ((),))
    exercise(one, "public.prg", "Preco", "PrecoPublico", ((),))

    for module in ("store.prg", "public.prg"):
        price = both.find(module, "Preco")
        check([s["file"] for s in price["sharedOrigins"]] == ["calls.ch"], price)
        refused(both, module, "Preco", "Subtotal", "ambiguous")
    refused(both, "main.prg", "Par", "Impar", "occupied")
    refused(both, "public.prg", "Dobrar", "Len", "candidate")
    local = one.find("main.prg", "n", "Main")
    check([r["source"]["line"] for r in local["references"] if r["role"] == "capture"] == [6], local)
    check(all(r["source"]["line"] < 12 for r in local["references"]), local)
    reader = Project(work, HERE / "classes", ["reader.prg"], ((),))
    child = reader.find("reader.prg", "cNome", "ChildReader_ReadChild")
    check([s["file"] for s in child["sharedOrigins"]] == ["reader.ch"], child)
    check(not any(r["source"]["line"] == 27 for r in child["references"]), "shadowed block parameter")
    print("OK shared .ch conflicts, collision, captures and shadowing")

    server = Project(work, ROOT / "contrib/hbhttpd", ["core.prg", "widgets.prg", "log.prg"],
                     ((),), [ROOT / "contrib/hbssl"])
    process = server.find("core.prg", "ProcessConnection")
    check([r["role"] for r in process["references"]] == ["address", "address", "definition"], process)
    check(set(server.preview("core.prg", "ProcessConnection", "ProcessClient")) == {"core.prg"}, process)
    check(server.find("core.prg", "IPAddr2Num")["physicalOrigins"] == 4, "IPAddr2Num")
    print("OK hbhttpd references and HRB preview")
