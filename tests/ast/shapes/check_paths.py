"""Native DECLARE, optional class rules, and source contracts with nested keys."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from analyze import HERE, ROOT, compile_probe
from source_contracts import inspect, preview

TOOLS = ROOT / "bin/linux/gcc"
MODULES = ["order.prg", "route.prg"]


def check(ok, evidence):
    if not ok:
        raise RuntimeError(evidence)


def declarations(work):
    src = work / "decl.prg"
    src.write_text("""DECLARE Caixa Ler() AS NUMERIC
DECLARE Dobro( n AS NUMERIC ) AS NUMERIC
PROCEDURE Main()
   DECLARE variavel
   M->variavel := 17
   OutStd( M->variavel, Dobro( 2 ), hb_eol() )
   RETURN
FUNCTION Dobro( n )
   RETURN n * 2
""")
    subprocess.run([TOOLS / "hbmk2", src.name, "-q0", "-quiet", "-gtstd", "-w3", "-es2"],
                   check=True, cwd=work, timeout=30)
    check(subprocess.check_output([work / "decl"], cwd=work, timeout=5).split() == [b"17", b"4"], src)
    src.write_text("""#include "hbclass.ch"
DECLARE Dobro( n AS NUMERIC ) AS NUMERIC
FUNCTION Dobro( n )
   RETURN n * 2
CREATE CLASS Caixa
   VAR Valor
   METHOD Ler() INLINE ::Valor
ENDCLASS
""")
    for disabled in (False, True):
        args = ["-dHB_CLS_NO_DECLARATIONS"] if disabled else []
        subprocess.run([TOOLS / "harbour", src.name, "-p", "-n", "-q0", "-i" + str(ROOT / "include"), *args],
                       check=True, cwd=work, timeout=10)
        ppo = src.with_suffix(".ppo").read_text().upper()
        for term in ("DECLARE DOBRO", "_HB_CLASS CAIXA", "_HB_MEMBER LER"):
            check((term in ppo) != disabled, term)
        check("ADDINLINE" in ppo and "ADDMULTIDATA" in ppo, ppo)
    print("OK native DECLARE and hbclass.ch with and without declarations")


def execute(folder):
    for mode in ("-gc0", "-gc3"):
        subprocess.run([TOOLS / "hbmk2", "main.prg", *MODULES, "-gtstd", "-w3", "-es2",
                        "-quiet", "-q0", mode], check=True, cwd=folder, timeout=30)
        output = subprocess.check_output([folder / "main"], cwd=folder, timeout=5)
        check(output.split() == b"Ana 50 45".split(), output)
        print(mode, output.decode().strip())


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    declarations(work)
    compile_probe(work)
    folder = work / "paths"
    shutil.copytree(HERE / "paths", folder)
    (work / "source").mkdir()
    shutil.copy(HERE / "source/syntax.ch", work / "source")
    source = folder / "order.prg"
    header = folder / "order.ch"
    original = source.read_text()
    schema = header.read_text()

    def scan():
        return inspect(folder, MODULES, work, "Consulta")

    baseline = scan()
    check(not baseline["diagnostics"], baseline)
    check(baseline["calls"][-1]["arguments"]["H"] == "PEDIDO", baseline)
    execute(folder)
    source.write_text('#include "hbclass.ch"\n' + original)
    check(not scan()["diagnostics"], "hbclass.ch coexistence")
    source.write_text('#define HB_CLS_NO_DECLARATIONS\n#include "hbclass.ch"\n' + original)
    stripped = scan()
    check(stripped["diagnostics"] == [dict(code="no-contracts")] and not stripped["fields"], stripped)
    print("OK no active contracts after hbclass.ch preprocessing")
    access = 'h[ "itens" ][ n ][ "preco" ]'
    for prefix, replacement, code in [
        ("", 'h[ "itens", n, "preco" ]', None),
        ("", 'h[ "itens" ][ 1 ][ "preco" ]', None),
        ("", 'h[ "itens" ][ n ][ cChave ]', "dynamic-key"),
        ('#define CHAVE "preco"', 'h[ "itens" ][ n ][ CHAVE ]', "indirect-key"),
        ('#xtranslate CHAVE => "preco"', 'h[ "itens" ][ n ][ CHAVE ]', "indirect-key"),
        ("", 'h[ "itens" ][ n ][ "inexistente" ]', "unknown-field"),
        ("", 'h[ "itens" ][ Executar() ][ "preco" ]', "unsupported-array-index"),
        ("", 'h[ "cliente" ][ "nome" ][ "x" ]', "index-on-scalar"),
    ]:
        source.write_text(prefix + "\n" + original.replace(access, replacement))
        report = scan()
        errors = report["diagnostics"]
        check(code in [d["code"] for d in errors] if code else not errors, errors)
        if code:
            try:
                preview(folder, report, "Item", "preco", "valor")
            except ValueError:
                pass
            else:
                raise AssertionError("unsafe preview")
        print("OK", replacement)
    header.write_text(schema + schema[schema.index("DECLARE HASH Pedido"):schema.index("DECLARE HASH Cliente")].replace("Pedido", "Outro"))
    source.write_text(original.replace("Ler( h AS HASH OF Pedido", "Ler( h AS HASH OF Outro"))
    check("argument-contract-mismatch" in [d["code"] for d in scan()["diagnostics"]], "nominal mismatch")
    header.write_text(schema)
    source.write_text(original)
    changes = preview(folder, baseline, "Item", "preco", "valor")
    check(set(changes) == {"order.ch", "order.prg"} and
          sum(data.count(b'"valor"') for data in changes.values()) == 4, changes)
    for file, data in changes.items():
        (folder / file).write_bytes(data)
    updated = scan()
    check(not updated["diagnostics"], updated)
    check(len([r for r in updated["fields"] if r["shape"] == "CLIENTE" and r["field"] == "preco"]) == 3, updated)
    execute(folder)
