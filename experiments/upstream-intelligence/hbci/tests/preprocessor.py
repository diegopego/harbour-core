"""Exercise PP provenance through a private installation and public CLI."""
import json
from pathlib import Path
import subprocess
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


def timeline():
    root = AREA / "timeline"
    root.mkdir()
    source = root / "timeline.prg"
    source.write_text("""#define PICK Alpha
FUNCTION Main()
   LOCAL x := PICK()
#define PICK Beta
   x += PICK()
#undef PICK
   RETURN x + PICK()
""")
    cli("init", "--file", source.name, root=root)
    index = cli("index", root=root)
    assert index["summary"]["accepted"] == 1, index
    page = cli("rules", "--name", "pick", root=root)
    rows = page["rows"]
    assert [row["action"] for row in rows] == [
        "install", "expand", "replace", "install", "expand", "remove"]
    assert [row["site"]["line"] for row in rows] == [1, 3, 4, 4, 5, 6]
    assert rows[1]["rule"] == rows[0]["rule"] != rows[4]["rule"] == rows[3]["rule"]
    argv = [str(CORE / "bin/linux/gcc/harbour"), str(source), "-n", "-q0", "-p", "-p+", "-o" + str(root) + "/"]
    result = subprocess.run(argv, cwd=root, capture_output=True, timeout=30)
    assert result.returncode == 0, result
    ppo = (root / "timeline.ppo").read_text()
    ppt = (root / "timeline.ppt").read_text()
    assert all(value in ppo for value in ("Alpha()", "Beta()", "PICK()")), ppo
    assert "#define >Alpha<" in ppt and "#define >Beta<" in ppt, ppt
    real = "tests/cls.prg"
    cli("init", "--file", real, "-I", "include", profile="rules")
    acceptance = cli("index", "--details", profile="rules")
    assert acceptance["summary"]["accepted"] == 1, acceptance
    class_rules = cli("rules", "--name", "CLASS", profile="rules")
    assert any(row["action"] == "expand" and row["rule_site"]["file"].endswith("/hbclass.ch")
               for row in class_rules["rows"] if row.get("rule_site")), class_rules
    return dict(local=rows, official_ppo=ppo, official_ppt=ppt, class_rule=class_rules["rows"][:3])


def expansions():
    root = AREA / "expansions"
    root.mkdir()
    (root / "generated.ch").write_text("""#command DISPLAY <e> => QOut( <e> )
#xcommand DOUBLE <e> => QOut( <e>, <e> )
#translate WALK( <e> ) => Outer( <e> )
#xtranslate JOIN( <a>, <b> ) => <a><b>
#xtranslate CHAIN( <a>, <b> ) => JOIN( <a>, <b> )()
""")
    (root / "mixed.prg").write_text("""#include "generated.ch"
FUNCTION Main()
   LOCAL result := ft_GCD( 6, 9 )
   LOCAL block := {|| ft_GCD( 6, 9 ) }
   ? ft_GCD( 6, 9 )
   IF ft_GCD( 6, 9 ) > 0
      Outer( ft_GCD( 6, 9 ) )
      DISPLAY ft_GCD( 6, 9 )
      DOUBLE ft_GCD( 6, 9 )
      WALK( ft_GCD( 6, 9 ) )
      Outer( CHAIN( Generated, Call ) )
   ENDIF
   RETURN ft_GCD( 6, 9 ) + result + Eval( block )

STATIC FUNCTION GeneratedCall()
   RETURN 1
""")
    cli("init", "--file", "mixed.prg", root=root)
    index = cli("index", "--details", root=root)
    assert index["summary"]["accepted"] == 1, index
    physical = cli("uses", "--name", "ft_GCD", root=root)
    assert sorted(row["site"][1] for row in physical["rows"]) == [3, 4, 5, 6, 7, 8, 10, 13], physical
    calls = cli("pp-calls", "--name", "ft_GCD", root=root)
    assert calls["observed"] == 5, calls
    assert [row["position"] for row in calls["rows"]].count("multiple") == 2, calls
    qout = cli("pp-calls", "--name", "QOut", root=root)
    assert qout["observed"] == 3 and all(row["site"] is None for row in qout["rows"]), qout
    composed, = cli("pp-calls", "--name", "GeneratedCall", root=root)["rows"]
    assert composed["position"] == "composite" and composed["target"] and composed["origin"], composed
    assert cli("uses", "--name", "GeneratedCall", root=root)["observed"] == 0
    return dict(physical=physical["rows"], transformed=calls["rows"], qout=qout["rows"], composed=composed)


def impact():
    root = AREA / "impact"
    root.mkdir()
    header = root / "edit.ch"
    header.write_text("#xcommand APPLY <x> => Touch( @<x> )\n")
    for i in range(3):
        body = "   APPLY value\n"
        if i == 2:
            body = "#ifdef THIRD\n" + body + "#endif\n"
        (root / f"unit{i}.prg").write_text(f"""#include "edit.ch"
FUNCTION Unit{i}()
   LOCAL value := {i}
{body}   RETURN value
""")

    def call(*args, profile="standard", code=0):
        return cli(*args, root=root, profile=profile, code=code)

    for profile, flags in (("standard", []), ("alternate", ["-D", "THIRD"])):
        call("init", "--dir", ".", *flags, profile=profile)
        answer = call("index", "--details", profile=profile)
        assert answer["summary"]["accepted"] == 3, answer

    def affected(*args, profile="standard"):
        return call("pp-impact", "--header", "edit.ch", "--line", "1", *args, profile=profile)

    before = affected()
    expected = ["include", "expansion", "call"] * 2 + ["include"]
    assert [row["kind"] for row in before["rows"]] == expected, before
    assert [row["kind"] for row in affected(profile="alternate")["rows"]] == expected + ["expansion", "call"]
    snap = str(before["snapshot"])
    left = affected("--limit", "3")
    right = affected("--offset", str(left["next_offset"]), "--expect-snapshot", snap)
    assert left["rows"] + right["rows"] == before["rows"]
    first, = call("pp-calls", "--unit", "unit0.prg", "--name", "Touch")["rows"]
    chain = call("pp-origin", "--unit", "unit0.prg", "--node", str(first["origin"]), "--expect-snapshot", snap)
    assert any(row.get("rule_site", {}).get("file") == str(header) for row in chain["rows"] if row.get("rule_site")), chain
    assert call("pp-calls", "--unit", "unit2.prg", "--name", "Touch")["observed"] == 0
    header.write_text(header.read_text().replace("Touch(", "TouchAgain("))
    stale = affected()
    assert stale["state"] == "stale" and not stale["rows"] and stale["diagnostics_observed"] == 3, stale
    refreshed = call("update", "--details")
    assert refreshed["summary"]["collected"] == 3, refreshed
    later = affected()
    assert [row["kind"] for row in later["rows"]] == expected, later
    assert {row["name"] for row in later["rows"] if row["kind"] == "call"} == {"TOUCHAGAIN"}, later
    past = affected("--snapshot", snap)
    assert past["state"] == "historical" and past["rows"] == before["rows"], past
    refusal = call("pp-origin", "--unit", "unit0.prg", "--node", str(first["origin"]),
                   "--expect-snapshot", snap, code=3)
    assert "snapshot mudou" in refusal["reason"], refusal
    return dict(before=before["rows"], after=later["rows"], origin=chain["rows"],
                stale=stale["diagnostics"], updated=refreshed["summary"], historical_equal=True)


def main():
    run([sys.executable, "-B", TOOL / "install.py", "install", "--prefix", PREFIX,
         "--compiler-source", CORE], nice=False)
    cases = {"26": headers, "27": timeline, "28": expansions, "29": impact}
    requested = sys.argv[2]
    results = {key: test() for key, test in cases.items() if requested in ("all", key)}
    assert results, requested
    output = json.dumps(dict(results=results, database_bytes=sum(
        path.stat().st_size for path in STATE.glob("*/index.sqlite"))), ensure_ascii=False, indent=2)
    print(output.replace(str(AREA), "$AREA").replace(str(CORE), "$CORE"))


if __name__ == "__main__":
    main()
