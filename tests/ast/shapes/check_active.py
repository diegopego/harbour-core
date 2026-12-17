"""Only active rules determine contracts. Keep PP occurrences and edit sites distinct."""
from pathlib import Path
import shutil
import tempfile

from analyze import HERE, compile_probe
from source_contracts import inspect, preview, references


def check(ok, evidence):
    if not ok:
        raise RuntimeError(evidence)


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp).resolve()
    compile_probe(work)
    folder = work / "sample"
    shutil.copytree(HERE / "source", folder)
    header = folder / "contracts.ch"
    original = header.read_text()
    rules = folder / "prices.ch"
    source = folder / "prices.prg"
    price = source.read_text()
    factory = folder / "factory.prg"
    factory_src = factory.read_text()

    def scan(*flags):
        return inspect(folder, ["factory.prg", "prices.prg"], work, defines=flags)

    # Identical input tokens, different PP rules. A removed field is not restored.
    header.write_text(original.replace('DECLARE HASH Produto', '''#ifdef SEM_PRODUTO
#xcommand DECLARE HASH Produto KEY <key> AS <type> =>
#endif
DECLARE HASH Produto'''))
    baseline = scan()
    check(not baseline["diagnostics"], baseline)
    erased = scan("SEM_PRODUTO")
    check({e["code"] for e in erased["diagnostics"]} == {"unresolved-contract"}, erased)
    print("OK inactive override ignored, active override removes the shape")

    header.write_text(original)
    factory.write_text(factory_src.replace('DECLARE Produto()', '''#ifdef SEM_RETORNO
#xcommand DECLARE Produto() AS HASH =>
#endif
DECLARE Produto()'''))
    removed = scan("SEM_RETORNO")
    check(not removed["diagnostics"] and not any(
        f["shape"] == "PRODUTO" and f.get("module") == "factory.prg" for f in removed["fields"]), removed)
    check(any(f["shape"] == "FORNECEDOR" and f.get("module") == "factory.prg"
              for f in removed["fields"]), removed)
    print("OK discarded annotation does not create a return contract")
    factory.write_text(factory_src)

    source.write_text(price.replace("PRECO DE hProduto,", "PRECO DE hProduto, ;\n      PRECO DE h,"))
    repeated = scan()
    refs = references(folder, repeated, "Produto", "preco")
    check(not refs["diagnostics"] and len(refs["fields"]) == 8 and refs["physicalOrigins"] == 7, refs)
    shared = [f for f in refs["fields"] if f["source"]["file"] == "prices.ch"]
    check(len(shared) == 2 and shared[0]["source"] == shared[1]["source"], shared)
    check({f["receiver"]["line"] for f in shared} == {6, 7}, shared)
    changes = preview(folder, repeated, "Produto", "preco", "precoVenda")
    check(changes["prices.ch"].count(b"precoVenda") == 1, changes)
    print("OK 8 occurrences, 7 origins, 2 receivers, 1 edit in prices.ch")

    rules.write_text('#ifdef OUTRO\n#xtranslate PRECO DE <h> => <h>\\[ "outro" \\]\n#else\n' +
                     rules.read_text() + '#endif\n')
    chosen = scan("OUTRO")
    check({d["code"] for d in chosen["diagnostics"]} == {"unknown-field"}, chosen)
    check(not scan()["diagnostics"], "inactive .ch rule should have no effect")
    print("OK selected .ch expansion")
