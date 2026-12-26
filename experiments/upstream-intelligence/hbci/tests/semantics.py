"""Run the published semantic queries in a disposable installation."""
import hashlib
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path
import sys

from projects import AREA, CORE, PREFIX, STATE, TOOL, cli, run


def classes():
    selections = {
        "src/rtl/tgetlist.prg": "HBGetList",
        "contrib/hbtip/client.prg": "TIPClient",
        "tests/clsicast.prg": None,
        "tests/clsdata.prg": None,
        "tests/clsscope.prg": None,
    }
    result = {}
    for index, (unit, name) in enumerate(selections.items()):
        profile = f"class-{index}"
        cli("init", "--file", unit, "-I", "include", "-I", "contrib/hbssl", profile=profile)
        indexed = cli("index", "--details", profile=profile)
        assert indexed["summary"]["accepted"] == 1, indexed
        page = cli("classes", "--details", "--limit", "100", profile=profile)
        links = [row for row in page["rows"]
                 if (row.get("class_name") or "").upper() == name.upper() and row["implementation"]] if name else []
        if name:
            assert links, page
            member = links[0]
            expected = {"src/rtl/tgetlist.prg": 146, "contrib/hbtip/client.prg": 165}
            assert member["implementation_line"] == expected[unit], member
            reverse = cli("classes", "--id", member["implementation"], profile=profile)
            assert any(row["id"] == member["id"] for row in reverse["rows"]), reverse
            routine = cli("functions", "--id", member["implementation"], profile=profile)
            assert routine["observed"] == 1, routine
        result[unit] = dict(observed=page["observed"], sample=(links or page["rows"])[:2])
    return result


def fixture(profile, source):
    root = AREA / profile
    root.mkdir()
    (root / "main.prg").write_text(source)
    cli("init", "--file", "main.prg", "-I", str(CORE / "include"), root=root, profile=profile)
    indexed = cli("index", "--details", root=root, profile=profile)
    assert indexed["summary"]["accepted"] == 1, indexed
    return root


def inheritance():
    profile = "inheritance"
    root = fixture(profile, """#include "hbclass.ch"
FUNCTION Probe( unknown )
   LOCAL x := Derived():Speak()
   RETURN { x, unknown:Speak(), Derived():Inherited(), unknown:Inherited() }

CREATE CLASS RootBase
   METHOD Inherited() INLINE 2
ENDCLASS

CREATE CLASS Base FROM RootBase
   DATA own
   METHOD Speak()
ENDCLASS

METHOD Speak() CLASS Base
   RETURN 1

CREATE CLASS Other FROM RootBase
   CLASSDATA own
   METHOD Speak() INLINE 3
ENDCLASS

CREATE CLASS Derived FROM Base, Other
   METHOD Speak()
ENDCLASS

METHOD Speak() CLASS Derived
   RETURN ::Super:Speak()
""")
    page = cli("classes", "--details", "--limit", "100", root=root, profile=profile)
    derived, = [r for r in page["rows"] if r["name"] == "Derived" and r["installation"] == "NEW"]
    assert [edge["name"] for edge in derived["bases"]] == ["BASE", "OTHER"], derived
    members = [r for r in page["rows"] if (r["name"] or "").upper() == "SPEAK"]
    assert {r["class_name"] for r in members} == {"Base", "Other", "Derived"}, members
    sends = cli("messages", "--name", "Speak", root=root, profile=profile)["rows"]
    named, = [r for r in sends if (r.get("receiver") or {}).get("name") == "DERIVED"]
    unknown, = [r for r in sends if r["site"] and r["site"]["line"] == 4]
    assert {r["class_name"] for r in named["member_candidates"] if r["paths"]} == {
        "Base", "Other", "Derived"}, named
    assert all(not row["paths"] for row in unknown["member_candidates"]), unknown
    assert all(row["dynamic_target"] is None for row in sends)
    inherited, dynamic = cli("messages", "--name", "Inherited", root=root, profile=profile)["rows"]
    candidate, = inherited["member_candidates"]
    assert candidate["class_name"] == "RootBase" and len(candidate["paths"]) == 2, inherited
    assert inherited["dynamic_target"] is None
    assert dynamic["candidates_observed"] == 1 and dynamic["dynamic_target"] is None, dynamic
    return dict(derived=derived, members=members, receiver=named, unknown=unknown, inherited=inherited,
                single_candidate=dynamic)


def variables():
    profile = "scopes"
    root = fixture(profile, """STATIC Shared
FUNCTION Probe( arg, ... )
   LOCAL localName := 1
   THREAD STATIC threaded := 2
   MEMVAR dynamicName
   FIELD amount IN Ledger
   PRIVATE shadow := 3
   PUBLIC globalName := 4
   Forward( @localName, , ... )
   Forward( @M->dynamicName, @dynamicName )
   RETURN { {|| localName + arg }, threaded, shared, dynamicName, unknownName, amount }

FUNCTION Other()
   PARAMETERS shadow
   RETURN shadow

FUNCTION Forward( ... )
   RETURN hb_AParams()
""")
    def query(*args):
        return cli(*args, root=root, profile=profile)
    dynamic = query("variables", "--limit", "100")["rows"]
    assert {"THREAD STATIC", "PRIVATE", "PUBLIC", "PARAMETERS", "MEMVAR", "FIELD"} <= {
        r.get("scope_label") for r in dynamic}, dynamic
    unknown, = [r for r in dynamic if r["name"] == "UNKNOWNNAME"]
    assert unknown["runtime_target"] is None and unknown["native_scope"] == 0, unknown
    lexical = query("references", "--at", "main.prg", "9", "14")
    captures = query("captures", "--name", "localName")
    assert captures["observed"] == 1, captures
    assert any(r["name"] == "DYNAMICNAME" and r.get("opcode") == 99 for r in dynamic), dynamic
    assert any(r["name"] == "DYNAMICNAME" and r.get("access") == "A" for r in dynamic), dynamic
    assert lexical["observed"] > 0, lexical
    return dict(dynamic=dynamic, lexical=lexical["rows"], captures=captures["rows"])


def fields():
    profile = "fields"
    root = fixture(profile, """#xcommand DOUBLE <x> => QOut( <x>, <x> )
FUNCTION Probe( aliasName )
   LOCAL Age := 1
   DOUBLE FirstTable->Age
   SecondTable->Age := Age
   ( aliasName )->Age := FIELD->Age
   M->Age := MEMVAR->Age
   RETURN Age
""")
    page = cli("fields", "--name", "Age", root=root, profile=profile)["rows"]
    first, = cli("fields", "--alias", "FirstTable", root=root, profile=profile)["rows"]
    assert (first["site"]["line"], first["events"], first["kind"]) == (4, 2, "aliased_field"), page
    assert {row["kind"] for row in page} == {"aliased_field", "computed_alias", "current_field"}, page
    assert {row["alias"] for row in page} == {"FIRSTTABLE", "SECONDTABLE", "FIELD", None}, page
    real = {}
    for i, path in enumerate(("tests/alias.prg", "tests/aliasrt.prg", "tests/rddtest/rddtst.prg")):
        recipe = f"fields-{i}"
        cli("init", "--file", path, "-I", "include", profile=recipe)
        indexed = cli("index", "--details", profile=recipe)
        assert indexed["summary"]["accepted"] == 1, indexed
        observed = cli("fields", "--limit", "100", profile=recipe)
        real[path] = dict(observed=observed["observed"], sample=observed["rows"][:4])
        if i == 1:
            generated = cli("fields", "--name", "AGE", profile=recipe)["rows"]
            assert any(row["site"] and row["site"]["line"] == 14 for row in generated), generated
    return dict(fixture=page, real=real)


def study_facts(action, name, page, root, profile):
    def query(*args):
        return cli(*args, root=root, profile=profile)["rows"]
    if action == "symbols":
        declaration, = page
        uses = query("references", "--id", declaration["id"])
        return dict(declaration=declaration["site"][1], uses=[row["site"][1] for row in uses])
    if action == "classes":
        member, = page
        sends = query("messages", "--name", name)
        candidates = [row for row in sends if any(candidate["id"] == member["id"]
                    for candidate in row["member_candidates"])]
        return dict(declaration=member["declaration_site"]["line"], implementation=member["implementation_line"],
                    candidate_sends=[row["site"]["line"] for row in candidates if row["site"]],
                    runtime_targets=[row["dynamic_target"] for row in sends])
    return dict(operations=[(row["site"]["line"] if row["site"] else None, row["kind"],
                             row.get("alias"), row.get("opcode"), row["events"]) for row in page])


def maintenance():
    studies = (
        ("src/rtl/tgetlist.prg", "Settle", "SettleCycle", "classes"),
        ("contrib/hbnf/gcd.prg", "nHold1", "nLargerCycle", "symbols"),
        ("tests/aliasrt.prg", "Age", "AgeCycle", "fields"),
    )
    observed = {}
    for index, (unit, old, new, action) in enumerate(studies):
        profile = f"maintenance-{index}"
        root = AREA / profile
        root.mkdir()
        original = CORE / unit
        before = original.read_bytes()
        clone = root / original.name
        clone.write_bytes(before)
        cli("init", "--file", clone.name, "-I", str(CORE / "include"),
            "-I", str(original.parent), root=root, profile=profile)
        initial = cli("index", "--details", root=root, profile=profile)
        assert initial["summary"]["accepted"] == 1, initial
        prior = cli(action, "--name", old, "--details", root=root, profile=profile)
        assert prior["observed"] > 0, prior
        before_facts = study_facts(action, old, prior["rows"], root, profile)
        changed, edits = re.subn(rb"\b" + old.encode() + rb"\b", new.encode(), before, flags=re.I)
        clone.write_bytes(changed)
        refreshed = cli("update", "--details", root=root, profile=profile)
        following = cli(action, "--name", new, "--details", root=root, profile=profile)
        assert refreshed["summary"]["accepted"] == 1, refreshed
        assert following["observed"] == prior["observed"], (following, prior)
        assert cli(action, "--name", old, root=root, profile=profile)["observed"] == 0
        assert cli(action, "--name", old, "--snapshot", str(initial["snapshot"]), root=root,
                   profile=profile)["observed"] == prior["observed"]
        after_facts = study_facts(action, new, following["rows"], root, profile)
        assert before_facts == after_facts, (before_facts, after_facts)
        assert original.read_bytes() == before
        observed[unit] = dict(old=old, new=new, edits=edits, observed=prior["observed"],
                              sample_before=prior["rows"][0], sample_after=following["rows"][0],
                              original_sha256=hashlib.sha256(before).hexdigest(),
                              edited_sha256=hashlib.sha256(changed).hexdigest(),
                              before_ms=initial["update_ms"], after_ms=refreshed["update_ms"],
                              links_before=before_facts, links_after=after_facts,
                              compiler_accepted_before=True, compiler_accepted_after=True,
                              behavior="indeterminado")
    return observed


def reserved():
    unit = "contrib/hbhttpd/log.prg"
    profile = "reserved"
    cli("init", "--file", unit, "-I", "include", profile=profile)
    index = cli("index", "--details", profile=profile)
    assert index["summary"]["accepted"] == 1, index
    member, = cli("classes", "--name", "IsOpen", profile=profile)["rows"]
    assert member["class_name"] == "UHttpdLog" and member["implementation_line"] == 78, member
    return dict(unit=unit, member=member)


def integrity():
    databases = list(STATE.rglob("index.sqlite"))
    for path in databases:
        with closing(sqlite3.connect(path)) as db:
            assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert not db.execute("PRAGMA foreign_key_check").fetchall()
    return dict(databases=len(databases), bytes=sum(path.stat().st_size for path in databases))


def main():
    installed = run([sys.executable, "-B", TOOL / "install.py", "install", "--prefix", PREFIX,
                     "--compiler-source", CORE], nice=False)
    build = json.loads(next(PREFIX.rglob("build.json")).read_text())
    cases = dict(classes=classes, inheritance=inheritance, variables=variables, fields=fields,
                 maintenance=maintenance, reserved=reserved)
    requested = sys.argv[2:]
    result = dict(installation=installed, binaries=build["binaries"], instrument=build["instrument_sha256"],
                  results={key: fn() for key, fn in cases.items() if not requested or key in requested},
                  integrity=integrity())
    print(json.dumps(result, ensure_ascii=False, indent=2).replace(str(AREA), "$AREA")
          .replace(str(CORE), "$CORE"))


if __name__ == "__main__":
    main()
