"""Exercise PP provenance through a private installation and public CLI."""
import hashlib
import json
import re
from pathlib import Path
import subprocess
import sys

from projects import AREA, CORE, STATE, PREFIX, TOOL, HBCI, OUTPUT, cli, open_hbp, package, run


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
    doubled = [row for row in calls["rows"] if row["position"] == "multiple"]
    assert len(doubled) == 2 and doubled[0]["physical_site"] == doubled[1]["physical_site"], calls
    assert all(row["physical_multiplicity"] == 2 and row["site"] is None for row in doubled), calls
    qout = cli("pp-calls", "--name", "QOut", root=root)
    assert qout["observed"] == 3 and all(row["site"] is None for row in qout["rows"]), qout
    history = str(qout["snapshot"])
    trace = cli("pp-origin", "--unit", "mixed.prg", "--node", str(qout["rows"][0]["origin"]),
                "--expect-snapshot", history, "--details", root=root)["rows"]
    assert any(row["kind"] == "physical" and row["line"] == 5 and row["bytes"] == "3f" for row in trace), trace
    assert any(row["kind"] == "capture" and "ft_GCD" in row["text"] and "6, 9" in row["text"]
               for row in trace), trace
    composed, = cli("pp-calls", "--name", "GeneratedCall", root=root)["rows"]
    assert composed["position"] == "composite" and composed["target"] and composed["origin"], composed
    assert cli("uses", "--name", "GeneratedCall", root=root)["observed"] == 0
    return dict(physical=physical["rows"], transformed=calls["rows"], qout=qout["rows"], output_origin=trace, composed=composed)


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


def reserved():
    record = {}
    library = "contrib/hbmlzo/hbmlzo.hbp"
    first = open_hbp(library, "reserved-library")
    record[library] = dict(summary=first["summary"], refusal=first.get("refusal"))
    assert first.get("refusal"), first
    for unit in ("utils/hbtest/rt_class.prg", "tests/clsicast.prg", "contrib/hbct/showtime.prg"):
        profile = "reserved:" + unit
        cli("init", "--file", unit, "-I", "include", profile=profile)
        result = cli("index", "--details", profile=profile)
        page = cli("includes", "--limit", "3", profile=profile)
        record[unit] = dict(summary=result["summary"], units=result["units"], headers=page["rows"])
    assert record["tests/clsicast.prg"]["summary"]["accepted"] == 1, record
    assert any(row["file"].endswith("/hbclass.ch") for row in record["tests/clsicast.prg"]["headers"]), record
    return record


def real_rule():
    unit, profile = "tests/clsicast.prg", "real-rule"
    cli("init", "--file", unit, "-I", "include", profile=profile)
    indexed = cli("index", profile=profile)
    assert indexed["summary"]["accepted"] == 1, indexed
    page = cli("pp-calls", "--unit", unit, "--name", "__clsLockDef", "--limit", "1", profile=profile)
    first, = page["rows"]
    assert first["site"] is None and first["origin"], first
    path = cli("pp-origin", "--unit", unit, "--node", str(first["origin"]), "--expect-snapshot",
               str(page["snapshot"]), profile=profile)
    assert any(node["rule_site"]["file"].endswith("/hbclass.ch") and node["rule_site"]["line"] == 233
               for node in path["rows"] if node.get("rule_site")), path
    inverse = cli("pp-impact", "--header", "include/hbclass.ch", "--line", "233", "--unit", unit,
                  "--limit", "100", profile=profile)
    assert any(item.get("name") == "__CLSLOCKDEF" and item["kind"] == "call" for item in inverse["rows"]), inverse
    counts = {kind: sum(row["kind"] == kind for row in inverse["rows"])
              for kind in ("include", "expansion", "call", "function_ref")}
    assert sum(counts.values()) == inverse["observed"] == 23, inverse
    return dict(module=unit, call=first, path=path["rows"], impact_counts=counts)


def coordinates():
    root = AREA / "coordinates"
    root.mkdir()
    raw = b'FUNCTION Main()\r\n\tQOut( "caf\xc3\xa9", Probe() )\r\n\tRETURN Probe()'
    (root / "lines.prg").write_bytes(raw)
    cli("init", "--file", "lines.prg", root=root)
    indexed = cli("index", "--details", root=root)
    assert indexed["summary"]["accepted"] == 1, indexed
    first = cli("uses", "--name", "Probe", "--limit", "1", root=root)
    second = cli("uses", "--name", "Probe", "--limit", "1", "--offset", "1",
                 "--expect-snapshot", str(first["snapshot"]), root=root)
    rows = first["rows"] + second["rows"]
    assert first["next_offset"] == 1 and second["next_offset"] is None, (first, second)
    for row, line in zip(rows, (2, 3), strict=True):
        _, actual_line, byte_column, begin, end = row["site"]
        assert actual_line == line and byte_column == raw.split(b"\n")[line - 1].index(b"Probe") + 1, row
        assert raw[begin:end] == b"Probe", row

    long_source = b'FUNCTION Long()\n' + b'   ? Probe()\n' * 240 + b'   RETURN 0\n'
    (root / "long.prg").write_bytes(long_source)
    cli("init", "--replace", "--file", "long.prg", root=root)
    assert cli("update", root=root)["summary"]["accepted"] == 1
    page = cli("pp-calls", "--name", "QOut", "--limit", "7", root=root)
    assert page["observed"] == 240 and page["returned"] == 7 and page["next_offset"] == 7, page
    maximum_bytes = OUTPUT[-1]["bytes"]
    assert maximum_bytes < 5000, page

    (root / "stripped.prg").write_bytes(b'FUNCTION CRInside()\n   RETURN \rProbe()\n')
    cli("init", "--replace", "--file", "stripped.prg", root=root)
    assert cli("update", root=root)["summary"]["accepted"] == 1
    assert cli("uses", "--name", "Probe", root=root)["observed"] == 0
    no_position, = cli("pp-calls", "--name", "Probe", root=root)["rows"]
    assert no_position["position"] == "unavailable", no_position
    integrity = cli("doctor", "--integrity", root=root)
    return dict(sites=[row["site"] for row in rows], page_bytes=maximum_bytes,
                query_ms=page["query_ms"], long_page={k: page[k] for k in ("observed", "returned", "next_offset")},
                stripped_cr=no_position, integrity=integrity)


def pragma():
    profile = "changes-gc"
    index = open_hbp("contrib/hbtip/hbtip.hbp", profile, *package("hbunix"), *package("hbssl"))
    assert index["summary"]["accepted"] == 18, index
    row, = cli("explain", "--unit", "contrib/hbtip/encqp.prg", "--details", profile=profile)["rows"]
    mode = row["provenance"]["emission_mode"]
    assert (mode["requested"], mode["initial"], mode["observed"]) == (0, 0, 3), mode
    assert len(mode["directives"]) == 1 and mode["directives"][0]["line"] == 47, mode
    assert mode["parity"]["variants"] == ["official", "observer_off", "observer_on"], mode
    root = AREA / "mode"
    root.mkdir()
    (root / "sequence.prg").write_text("""#ifdef DISABLED
#pragma -gc2
#endif
#pragma -gc3
#pragma -gc0
FUNCTION Sequence()
   RETURN 0
""")
    cli("init", "--file", "sequence.prg", "--mode", "0", root=root)
    assert cli("index", "--details", root=root)["summary"]["accepted"] == 1
    row, = cli("explain", "--details", root=root)["rows"]
    sequence = row["provenance"]["emission_mode"]
    assert sequence["observed"] == 0 and [(step["line"], step["previous"], step["effective"])
            for step in sequence["directives"]] == [(4, 0, 3), (5, 3, 0)], sequence
    return dict(encqp=mode, sequence=sequence)


def batch():
    args = [HBCI, "--project", CORE, "--state-dir", STATE / "batch",
            "index-projects", "--family", "contrib", "--except", "contrib/hbblink/hbblink.hbp"]
    for name in ("hbct", "hbtip", "hbunix", "hbssl", "hbfship", "hbxpp"):
        args.extend(package(name))
    report = run(args)
    rows = report["rows"]
    assert report["projects"] == len(rows) == 74, report
    by_name = {row["path"]: row for row in rows}
    assert by_name["contrib/hbct/hbct.hbp"]["counts"]["accepted"] > 0
    assert by_name["contrib/hbtip/hbtip.hbp"]["counts"]["accepted"] == 18
    assert by_name["contrib/hbhttpd/hbhttpd.hbp"]["counts"]["accepted"] == 3
    keys = ("discovered", "eligible", "selected", "attempted", "accepted", "refused", "excluded",
            "reused", "ch_physical", "ch_participations")
    counts = {key: sum(row.get("counts", {}).get(key, 0) for row in rows) for key in keys}
    return dict(projects=report["projects"], counts=counts, rows=rows)


def emission_parity():
    work = AREA / "parity"
    work.mkdir()
    fixture = work / "combo.prg"
    fixture.write_text("""#xtranslate APP( <x> ) => Forward( @<x> )
FUNCTION Example()
   LOCAL value := 7
   LOCAL block := {|| APP( value ) }
   ? APP( value )
   RETURN Eval( block )
""")
    invalid = work / "invalid.prg"
    invalid.write_text("FUNCTION Invalid()\n   RETURN (\n")
    build = PREFIX / "lib/hbci/current/build"
    variants = [("reference", False), ("observed", False), ("observed", True)]
    checks = {}
    for src, mode, expected in ((fixture, 0, 0), (fixture, 3, 0), (invalid, 3, 1),
                                (CORE / "tests/clsicast.prg", 3, 0),
                                (CORE / "contrib/hbmisc/fileread.prg", 0, 0)):
        outcomes = []
        for variant, events in variants:
            area = work / (variant + ("-on" if events else ""))
            area.mkdir(exist_ok=True)
            for path in area.iterdir():
                path.unlink()
            env = {"LC_ALL": "C", "TZ": "UTC"}
            if events:
                env.update(UP18B_RUN="0" * 32, UP18B_EVENTS=str(area / "events.tsv"))
            argv = [str(build / variant / "harbour"), str(src), "-n", "-q0", f"-gc{mode}",
                    "-i" + str(CORE / "include"), "-o" + str(area) + "/", "-p" + str(area) + "/", "-p+"]
            result = subprocess.run(argv, cwd=work, env=env, capture_output=True, timeout=30)
            products = {p.name: p.read_bytes() for p in area.iterdir() if p.name != "events.tsv"}
            outcomes.append((result.returncode, result.stdout, result.stderr, products))
        assert outcomes[0] == outcomes[1] == outcomes[2], (src, mode)
        status, _, _, products = outcomes[0]
        assert status == expected, (src, mode, status, outcomes[0][2])
        if status == 0:
            assert {".c", ".ppo", ".ppt"} <= {Path(name).suffix for name in products}
        checks[f"{src.name}-gc{mode}"] = dict(status=status, products={
            name: dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest()) for name, data in products.items()})
    return checks


def compare_clean_areas():
    clocks = {"query_ms", "collect_ms", "decode_ms", "import_ms", "persist_ms", "update_ms", "installation_ms"}

    def canonical(value):
        if isinstance(value, dict):
            return {key: canonical(item) for key, item in value.items() if key not in clocks}
        if isinstance(value, list):
            return [canonical(item) for item in value]
        if isinstance(value, str):
            value = re.sub(r"^[0-9a-f]{12}:(\d+):", r"$INDEX:\1:", value)
            return re.sub(r"^(\$INDEX:\d+:)[0-9a-f]{20}$", r"\1$SITE", value)
        return value

    runs = [json.loads((AREA / f"clean-{key}.json").read_text()) for key in ("a", "b")]
    first, second = map(canonical, runs)
    assert first["results"] == second["results"], "projeções canônicas divergentes"
    digest = hashlib.sha256(json.dumps(first["results"], sort_keys=True).encode()).hexdigest()
    print(json.dumps(dict(equal=True, sha256=digest, database_bytes=[r["database_bytes"] for r in runs],
                          long_query_ms=[r["results"]["30"]["query_ms"] for r in runs]), indent=2))


def main():
    requested = sys.argv[2]
    if requested == "compare":
        compare_clean_areas()
        return
    installation = run([sys.executable, "-B", TOOL / "install.py", "install", "--prefix", PREFIX,
                        "--compiler-source", CORE], nice=False)
    build = json.loads((PREFIX / "lib/hbci/current/build/build.json").read_text())
    cases = {"26": headers, "27": timeline, "28": expansions, "29": impact,
             "30-reserved": reserved, "30": coordinates, "real-rule": real_rule,
             "parity": emission_parity, "pragma": pragma, "batch": batch}
    suites = {"all": {"26", "27", "28", "29", "30"},
              "review": {"30-reserved", "parity", "pragma", "batch"}}
    results = {key: test() for key, test in cases.items() if key in suites.get(requested, {requested})}
    assert results, requested
    output = json.dumps(dict(results=results, installation=installation,
                             observer=build["instrument_sha256"], binaries=build["binaries"], database_bytes=sum(
        path.stat().st_size for path in STATE.rglob("index.sqlite"))), ensure_ascii=False, indent=2)
    print(output.replace(str(AREA), "$AREA").replace(str(CORE), "$CORE"))


if __name__ == "__main__":
    main()
