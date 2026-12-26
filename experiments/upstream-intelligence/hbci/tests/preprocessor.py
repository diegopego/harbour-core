"""Exercise PP provenance through a private installation and public CLI."""
import json
from pathlib import Path
import sys

from projects import AREA, CORE, STATE, PREFIX, TOOL, cli, open_hbp, run


def headers():
    root = AREA / "headers"
    for folder in ("a", "b"):
        (root / folder).mkdir(parents=True)
    (root / "main.prg").write_text('#include "top.ch"\n#include "top.ch"\nFUNCTION Main()\nRETURN CHOICE\n')
    (root / "top.ch").write_text('#include <choice.ch>\n')
    (root / "b/choice.ch").write_text("#define CHOICE 2\n")

    def call(profile, *args):
        return cli(*args, root=root, profile=profile)

    a, b = "first", "second"
    for profile, options in ((a, ["-I", "a", "-I", "b"]), (b, ["-I", "b", "-I", "a"])):
        call(profile, "init", "--file", "main.prg", *options)
        index = call(profile, "index")
        assert index["summary"]["accepted"] == 1, index
    initial = call(a, "includes", "--all")
    paths = [row["chain"] for row in initial["rows"] if row["kind"] == "open"]
    first = [str(root / name) for name in ("main.prg", "top.ch", "b/choice.ch")]
    assert paths.count(first) == 2, initial
    assert any(row["kind"] == "miss" and row["file"] == str(root / "a/choice.ch")
               for row in initial["rows"]), initial
    assert call(a, "includes", "--header", "b/choice.ch")["observed"] == 1
    (root / "a/choice.ch").write_text("#define CHOICE 1\n")
    assert call(a, "includes")["state"] == "stale"
    assert call(b, "includes")["state"] == "current"
    assert call(a, "update")["summary"]["collected"] == 1
    assert call(a, "includes", "--header", "a/choice.ch")["observed"] == 1
    (root / "a/choice.ch").unlink()
    assert call(a, "includes")["state"] == "stale"
    assert call(a, "update")["summary"]["collected"] == 1
    (root / "a/choice.ch").write_text("#define CHOICE 1\n")
    call(a, "init", "--replace", "--file", "main.prg", "-I", "b", "-I", "a")
    assert call(a, "update")["summary"]["accepted"] == 1
    assert call(a, "includes", "--header", "b/choice.ch")["observed"] == 1
    assert call(a, "includes", "--header", "a/choice.ch")["observed"] == 0
    assert call(b, "includes")["state"] == "current"

    real = {}
    for lib in ("hbnf", "hbmisc"):
        index = open_hbp(f"contrib/{lib}/{lib}.hbp", lib)
        assert index["summary"]["accepted"] > 0, index
        page = cli("includes", "--limit", "2", profile=lib)
        assert page["observed"] > 0, page
        real[lib] = dict(counts=index["summary"], openings=page["observed"], examples=page["rows"])
    return dict(fixture=initial["rows"], real=real)


def main():
    run([sys.executable, "-B", TOOL / "install.py", "install", "--prefix", PREFIX,
         "--compiler-source", CORE], nice=False)
    cases = {"26": headers}
    requested = sys.argv[2]
    results = {key: test() for key, test in cases.items() if requested in ("all", key)}
    assert results, requested
    output = json.dumps(dict(results=results, database_bytes=sum(
        path.stat().st_size for path in STATE.glob("*/index.sqlite"))), ensure_ascii=False, indent=2)
    print(output.replace(str(AREA), "$AREA").replace(str(CORE), "$CORE"))


if __name__ == "__main__":
    main()
