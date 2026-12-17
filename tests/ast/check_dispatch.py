"""Differential dispatch tests for the messages fixture, Linux/GCC, single thread."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from messages import Messages, ROOT, build, origin
from selector_plan import plan

HERE = Path(__file__).resolve().parent
MODULES = ("main.prg", "models.prg", "extension.prg")
XHB = ROOT / "contrib/xhb"


def probe(work):
    vm = ROOT / "src/vm"
    classes = (vm / "classes.c").read_text()
    anchor = "PHB_SYMB hb_objGetMethod( PHB_ITEM pObject,"
    before, decl, after = classes.partition(anchor)
    hook = "return hb_clsValidScope( pMethod, pStack );"
    if not decl or after.count(hook) != 2:
        raise RuntimeError("review object dispatch paths before instrumenting this VM")
    after = after.replace(hook, "return dispatchProbe( pMethod, pStack, pObject, pMessage );")
    (work / "classes.c").write_text(before + '#include "dispatch_probe.h"\n' + decl + after)
    shutil.copy(vm / "hvmall.c", work)
    obj = work / "probe.o"
    subprocess.run(["gcc", "-std=gnu11", "-I", HERE, "-I", vm, "-I", ROOT / "include",
                    "-c", work / "hvmall.c", "-o", obj], check=True, timeout=60)
    return obj


def execute(folder, mode, obj):
    subprocess.run([ROOT / "bin/linux/gcc/hbmk2", *MODULES, obj, "-i" + str(XHB),
                    "-gtstd", "-w3", "-es2", "-q0", "-quiet", mode],
                   cwd=folder, check=True, timeout=30)
    result = subprocess.run([folder / "main"], cwd=folder, capture_output=True,
                            timeout=5, check=True)
    events = [s.split("\t")[1:] for s in result.stderr.decode().splitlines()
              if s.startswith("SEND\t")]
    return result.stdout.split(), events


def substitute(folder, file, old, new):
    path = folder / file
    data = path.read_bytes()
    assert data.count(old) == 1, old
    path.write_bytes(data.replace(old, new))


def edit(folder, changes):
    for file, start, end in sorted(changes, reverse=True):
        path = folder / file
        data = path.read_bytes()
        assert data[start:end] == b"Valor"
        path.write_bytes(data[:start] + b"ValorNovo" + data[end:])


def coordinated(index, folder, out):
    def preview(*owners, new="ValorNovo"):
        return plan(index, folder, owners, "Valor", new)

    partial = preview("Especial")
    assert partial["impacts"] == [dict(receiver="ESPECIAL", before=["ESPECIAL"], oldAfter=["ESQUERDA"])]
    shared = [c for c in partial["conflicts"] if c["reason"] == "shared-origin"]
    assert len(shared) == 1 and shared[0]["file"] == "read.ch"
    assert shared[0]["outside"] == ["DIREITA", "ESQUERDA"] and len(shared[0]["uses"]) == 3
    assert len(partial["proposals"]) == 4 and len(partial["conflicts"]) == 3
    assert all(site["file"] != "read.ch" for site in partial["proposals"])
    collision = preview("Especial", new="viaSELF")
    assert any(c["reason"] == "destination-in-use" and c["owners"] == ["ESQUERDA"]
               for c in collision["conflicts"])
    assert any(c["reason"] == "paired-writer" for c in preview("Outra")["conflicts"])
    full = preview("Esquerda", "Especial", "Direita")
    assert not full["conflicts"] and len(full["proposals"]) == 18
    assert [(r["reason"], r["receiver"]) for r in full["review"]] == [
        ("dynamic", "B"), ("unresolved", "SOLTO")]
    headers = [p for p in full["proposals"] if p["file"] == "read.ch"]
    assert len(headers) == 1 and len(headers[0]["uses"]) == 3
    assert all((folder / f.name).read_bytes() == f.read_bytes() for f in (HERE / "messages").iterdir())
    if out:
        for label, data in [("partial", partial), ("family", full), ("collision", collision)]:
            (out / (label + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    changes = {origin(site) for site in full["proposals"]}
    report = index.find("Valor")
    edit(folder, changes)
    # Two manual decisions for this fixture only. Never rewrite arbitrary strings.
    assert [s["receiver"] for s in report["sends"] if not s["candidates"]] == ["SOLTO"]
    assert [s["receiver"] for s in report["dynamic"]] == ["B"]
    substitute(folder, "main.prg", b"solto:Valor()", b"solto:ValorNovo()")
    substitute(folder, "main.prg", b'LOCAL msg := "Valor"', b'LOCAL msg := "ValorNovo"')
    print(len(changes), "physical AST edits plus two fixture-specific changes")


def test(work, out):
    build(work)
    obj = probe(work)
    index = Messages(work, HERE / "messages", MODULES, [XHB])
    partial = {origin(index.members["ESPECIAL", "VALOR"]["source"])}
    cases = {}
    for name in ("base", "partial", "equal", "equal_partial", "coordinated"):
        folder = work / name
        shutil.copytree(HERE / "messages", folder)
        if name.endswith("partial"):
            edit(folder, partial)
        if name.startswith("equal"):
            substitute(folder, "models.prg", b"INLINE 30", b"INLINE 10")
        if name == "coordinated":
            coordinated(index, folder, out)
            after = Messages(work, folder, MODULES, [XHB])
            assert {s["owner"] for s in after.find("Valor")["signatures"]} == {"OUTRA"}
            assert len(after.find("ValorNovo")["signatures"]) == 5
            if out:
                shutil.copytree(folder, out / "coordinated")
        for mode in ("-gc0", "-gc3"):
            values, events = execute(folder, mode, obj)
            rows = [e for e in events if e[4] in {"VALOR", "VALORNOVO", "_VALOR", "FVALOR"}]
            assert len(rows) == 19 and len(values) == 18
            if out:
                (out / (name + mode + ".tsv")).write_text(
                    "caller\\tline\\treceiver\\tlookup\\tselector\\towner\\n" +
                    "".join("\\t".join(row) + "\\n" for row in rows))
                (out / (name + mode + ".txt")).write_bytes(b" ".join(values) + b"\\n")
            if mode == "-gc0":
                cases[name] = values, rows
            else:
                assert cases[name] == (values, rows)
    assert cases["base"][0] == b"10 30 10 30 10 10 20 10 20 30 4 77 30 30 30 11 20 30".split()
    for before, after, count in (("base", "partial", 7), ("equal", "equal_partial", 0)):
        values, rows = cases[before]
        other, changed = cases[after]
        assert sum(a != b for a, b in zip(values, other)) == count
        diff = [(a, b) for a, b in zip(rows, changed) if a != b]
        assert len(diff) == 7
        assert all(a[:-1] == b[:-1] and (a[-1], b[-1]) == ("ESPECIAL", "ESQUERDA")
                   for a, b in diff)
        print(after, count, "changed results, 7 changed dispatches")
    values, rows = cases["base"]
    expected = [row[:4] + ["VALORNOVO", row[5]] if row[5] in {"ESPECIAL", "ESQUERDA", "DIREITA"}
                else row for row in rows]
    assert cases["coordinated"] == (values, expected)
    print("OK coordinated: 18 values, 19 resolved sends, both backends")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        args.out.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(tmp).resolve(), args.out)
