"""Run from a Git checkout with this build's harbour and hbmk2 on PATH."""
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORDS = "record let pure in mut inout move frozen require ensure".split()


def inventory():
    def table(file, name):
        body = (ROOT / file).read_text().split(name + "[] =", 1)[1].split("};", 1)[0]
        return re.findall(r'^\s*\{\s*"([^"]+)"', body, re.M)

    operators = table("src/pp/ppcore.c", "s_operators")
    keys = table("src/compiler/complex.c", "s_keytable")
    print("PP table", len(operators), *operators)
    print("Lexer table", len(keys), *keys)
    paths = subprocess.check_output(["git", "ls-files", "-z", "--", "*.ch", "*.prg"], cwd=ROOT)
    headers = rules = 0
    for path in paths.decode().strip("\0").split("\0"):
        if path.startswith("tests/ast/lexical/"):
            continue
        data = (ROOT / path).read_bytes().decode("latin1")
        if path.endswith(".ch"):
            headers += 1
            rules += len(re.findall(r"(?im)^[ \t]*#[ \t]*x?(?:command|translate)\b", data))
        for i, line in enumerate(data.splitlines(), 1):
            if "~>" in line or re.search(r"^\s*#\s*pragma\s+operator\b", line, re.I):
                print("candidate", path, i)
    print("Tracked .ch files", headers, "rule starts", rules)
    print("Candidate names in lexer table", *(w for w in WORDS if w.upper() in keys))


def run(folder, *args, fail=False):
    result = subprocess.run(args, cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            timeout=30, stdin=subprocess.DEVNULL)
    out = result.stdout.decode(errors="replace")
    if (fail and (result.returncode != 1 or "E0030" not in out)) or (not fail and result.returncode):
        raise RuntimeError((args, result.returncode, out))
    return " ".join(out.split())


def check(folder):
    for file in ("probe.prg", "fields.ch", "prices.ch", "prices.prg"):
        shutil.copy(HERE / file, folder)
    for backend in ("-gc0", "-gc3"):
        run(folder, "hbmk2", "probe.prg", "prices.prg", "-gtstd", "-q0", "-quiet", "-p", backend)
        output = run(folder, str(folder / "probe"))
        expected = ("names 55 18 fields 18 99 88 25 25 25 accessors 18 88 with 25 dot 1.0 .T. "
                    "mArray[1] 18 mObject:Preco 25 mArray~>Preco error 1449 "
                    "mArray.Preco error 1449 mArray:Preco error 1004 .5 * 2 1.0")
        if output != expected:
            raise RuntimeError((backend, output))
        print(backend, output)

    rule = r"#xtranslate <p> ~> Preco => <p>\[ 1 \]"
    short, long = "#pragma operator ~> +", "#pragma operator ~>> -"
    cases = [
        ("plain", "", "a~>Preco", "a~>Preco", True),
        ("dot", "", "a.Preco", "a.Preco", True),
        ("pragma-only", "#pragma operator ~>", "a~>Preco", "a~>Preco", True),
        ("split", '#include "fields.ch"', "a~ >Preco", "a~ >Preco", True),
        ("split-rule-only", rule, "a~ >Preco", "a[ 1 ]", False),
        ("write", '#include "fields.ch"', "( a~>Preco := 22 )", "( a[ 1 ] := 22 )", False),
        ("colon", rule.replace("~>", ":"), "o:Preco", "o[ 1 ]", False),
        ("prefix-first", short + "\n" + long, "3~>>2", "3+>2", True),
        ("long-first", long + "\n" + short, "3~>>2", "3-2", False),
        ("quoted", '#include "fields.ch"', '"a~>Preco"', '"a~>Preco"', False),
    ]
    for name, header, expr, expansion, fail in cases:
        (folder / "case.ch").write_text(header + "\n")
        (folder / "case.prg").write_text(
            '#include "case.ch"\nPROCEDURE Main()\nLOCAL a := { 1 }, o := ErrorNew()\n'
            'LOCAL x := ' + expr + '\nRETURN\n')
        (folder / "case.ppo").unlink(missing_ok=True)
        run(folder, "harbour", "case.prg", "-p", "-q0", "-n", fail=fail)
        ppo = (folder / "case.ppo").read_text()
        if "LOCAL x := " + expansion not in ppo.splitlines():
            raise RuntimeError((name, ppo))
        print(name, expansion, "E0030" if fail else "OK")


if __name__ == "__main__":
    inventory()
    with TemporaryDirectory() as tmp:
        check(Path(tmp).resolve())
