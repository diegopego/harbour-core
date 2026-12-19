"""Audit missing native reductions with Bison's XML report and differential probes."""
from collections import Counter
from pathlib import Path
import hashlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from check_native_syntax import ROOT, corpus, observe, parser_path, run


def table(source, name):
    body = source.split(" " + name + "[] =")[1].split("}")[0]
    return list(map(int, re.findall(r"\d+", body)))


def productions(work):
    # Numeric annotations below depend on both productions and semantic actions.
    digest = hashlib.sha256((ROOT / "src/compiler/harbour.y").read_bytes()).hexdigest()
    if digest != "eec1c9ff6721ec40968860fb3cc0a7006e211c9b0700354dfdd4a85c8b1c016b":
        raise SystemExit("Review the reduction classification for this version of harbour.y")
    xml = work / "rules.xml"
    subprocess.run(["bison", "--xml=" + str(xml), "-o", work / "parser.c",
                    "src/compiler/harbour.y"], cwd=ROOT, check=True)
    grammar = ET.parse(xml).find("grammar")
    symbols = {s.get("name"): int(s.get("symbol-number")) for s in grammar.find("nonterminals")}
    parser = (ROOT / parser_path()).read_text()
    generated = (work / "parser.c").read_text()
    lhs, sizes = table(parser, "yyr1"), table(parser, "yyr2")
    lines = table(generated, "yyrline")
    rules = {}
    for rule in grammar.find("rules"):
        # XML starts at 0, the C parser reserves index 0.
        i = int(rule.get("number")) + 1
        name = rule.findtext("lhs")
        rhs = [s.text for s in rule.findall("rhs/symbol")]
        assert symbols[name] == lhs[i] and len(rhs) == sizes[i], i
        rules[i] = (lines[i], name, rhs)
    assert len(rules) == len(lhs) - 1 == len(sizes) - 1
    return rules


def trials(work):
    accepted = set()
    examples = [
        "DECLARE Foo( @cb(,) )", "DECLARE Foo( x, @cb() )",
        "DECLARE Foo( OPTIONAL @cb(), OPTIONAL @x, OPTIONAL @cb2() )",
        "DECLARE CLASS C x AS NUMERIC", "DECLARE C f( OPTIONAL @x )",
        "DECLARE C f( x, ... )", "DECLARE C f( x, OPTIONAL @y )",
        "DECLARE C f( x, OPTIONAL @y, ... )",
        "DO CASE\nEND", "DO WHILE .F.\nEND", "WITH OBJECT a\nEND", "SWITCH a\nCASE 1\nEND",
        "DO Handler", "DO Handler WITH ,", "DYNAMIC Foo, Bar",
        "FOR EACH m->x IN a\nNEXT", "FOR EACH x IN @a\nNEXT",
        "DO CASE\nENDCASE", "DO CASE\nOTHERWISE\nENDCASE",
        "PRIVATE &a[1]", "LOCAL b[1][2]", '_PROCREQ_("A")', '_PROCREQ_("A"+"B")',
    ]
    examples.extend("FOR " + var + " := 1 TO 3\nEND"
                    for var in ("a[1]", "(a)", "o:x", "&a", "&(a)"))
    examples.extend("LOCAL b AS " + kind for kind in
                    ("USUAL", "ARRAY OF CLASS Foo", "BLOCK", "OBJECT", "ARRAY", "ARRAY OF NUMERIC", "ARRAY OF DATE",
                     "ARRAY OF LOGICAL", "ARRAY OF ARRAY", "ARRAY OF BLOCK"))
    examples.extend("Sink( " + expr + " )" for expr in
                    ("FIELD->FIELD->x", "FIELD->(a)->x", "FIELD->&a->x", "FIELD->&(a)->x",
                     "QSelf()[1]", "@m->x", "@&a", "@a[1]", "(a)[1]", "&(a)->x", "&a->(a)",
                     "&(a)->(a)", "a AS NUMERIC", "Foo() AS NUMERIC", "(a) AS NUMERIC",
                     "o:x AS NUMERIC", "iif(a,a,a)[1]", "a->(a)[1]", "{=>}[a]"))

    def sample(body, *flags, reject=False):
        source = work / "sample.prg"
        source.write_text("PROCEDURE Demo(a)\n" + body + "\nRETURN\n")
        rules = set()
        ok = observe(work, work, [source.name, "-n", "-m", *flags], rules, optional=True)
        assert ok != reject, (body, flags)
        return rules

    for body in examples:
        accepted.update(sample(body))
    first = work / "first.prg"
    first.write_text("DECLARE Foo( x )\nPROCEDURE Demo()\nRETURN\n")
    observe(work, work, [first.name, "-n", "-m"], accepted)
    sample("Sink( @field->x )", reject=True)
    sample("Sink( {=>}[a] )", "-kc", reject=True)
    sequence = "BEGIN SEQUENCE\nEND SEQUENCE"
    standard = sample(sequence)
    raw = sample(sequence, "-u")
    assert 611 in raw - standard
    assert {232, 233, 235, 294, 567, 570} <= accepted
    return accepted | standard | raw, {611, 210}


def category(i, name, rhs, accepted, profiles):
    if i in profiles:
        return "profile"
    if i in accepted:
        return "accepted"
    if name.startswith(("$", "@")):
        return "internal"
    if any(s in ("error", "ENDERR") or s.startswith("ErrEnd") for s in [name, *rhs]):
        return "recovery"
    # Explicit hb_compErrorAlias actions and duplicated OTHERWISE in harbour.y.
    if i in {130, 202, 532, *range(166, 175), *range(181, 194)}:
        return "diagnostic"
    if name.endswith("Alias") and name not in ("FieldAlias", "FieldVarAlias"):
        return "alias-intermediate"
    return {"IdentName": "contextual-name", "Line": "line-directive",
            "LineStat": "line-directive", "VariableAt": "indexing",
            "LeftExpression": "statement-left", "BlockVars": "variadic",
            "ExtExpression": "variadic"}[name]


def audit(work):
    rules = productions(work)
    run("sh", "tests/ast/build-probe.sh", work, "--syntax", cwd=ROOT)
    missing = corpus(work)
    accepted, profiles = trials(work)
    counts = Counter()
    for i in sorted(missing):
        line, name, rhs = rules[i]
        label = category(i, name, rhs, accepted, profiles)
        counts[label] += 1
        print(i, label, "harbour.y:" + str(line), name, "->", *rhs)
    print("Baseline gaps:", len(missing), dict(counts))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        audit(Path(tmp))
