"""Verify native parser edges, compiler expression kinds and unchanged HRBs."""
from pathlib import Path
import json
import re
import tempfile

from routine_preview import ROOT, BIN, run, discover

program = """FUNCTION Inspect( a, n, c )
   LOCAL i, x
   STATIC saved := 0
   FOR i := 1 TO n
      IF ! Empty( a )
         x := { i++, -n, @Inspect(), {| k | k + n }, iif( n > 1, n, 2.5 ), a[ i ], 0d20251101 }
      ENDIF
   NEXT
   DO WHILE n > 0
      n--
   ENDDO
   BEGIN SEQUENCE
      DO CASE
      CASE n == 1
         x := TestCall( @n, FIELD->Title, &( c ) )
      OTHERWISE
         saved := saved + 1
      ENDCASE
   RECOVER
      x := NIL
   END SEQUENCE
   RETURN x
"""


def visit(tree):
    if isinstance(tree, dict):
        if "kind" in tree:
            yield tree["kind"]
        for child in tree.values():
            yield from visit(child)
    elif isinstance(tree, list):
        for child in tree:
            yield from visit(child)


def check(work):
    (work / "flow.prg").write_text(program)
    args = ["flow.prg", "-n", "-gh", "-q0"]
    run(work / "bindings", work / "flow.jsonl", *args, "-otest.hrb", cwd=work)
    run(BIN / "harbour", *args, "-obase.hrb", cwd=work)
    assert (work / "test.hrb").read_bytes() == (work / "base.hrb").read_bytes()
    events = [json.loads(row) for row in (work / "flow.jsonl").read_bytes().splitlines()]
    assert events[-1]["event"] == "commit"
    roots = set()
    names = set()
    for node in events:
        if node["event"] == "syntax":
            for child in node["children"]:
                roots.remove(child)
            roots.add(node["id"])
            names.add(node["name"])
            last = node
    assert roots == {last["id"]} and last["name"] == "Main"
    assert {"VarDefs", "Function", "IfEndif", "ForNext", "BeginSeq", "WhileBegin", "DoCase"} <= names
    kinds = {k for e in events if e["event"] == "expression" for k in visit(e["tree"])}
    expected = {"unary", "functionRef", "block", "iif", "index", "double", "date",
                "variableRef", "aliasVar", "macro"}
    assert expected <= kinds and "opaque" not in kinds, kinds
    # Static inventory only. It complements runtime coverage.
    header = (ROOT / "include/hbcompdf.h").read_text()
    enum = header[header.index("HB_ET_NONE = 0"):header.index("} HB_EXPR_OPERATOR;")]
    operators = set(re.findall(r"\bHB_E[OT]_\w+", enum))
    hook = (ROOT / "src/compiler/asthook.c").read_text()
    covered = set(re.findall(r"\bHB_E[OT]_\w+", hook))
    covered.update("HB_EO_" + op for op in re.findall(r"HB_AST_CASE\( ([A-Z]+) \)", hook))
    assert not operators - covered, operators - covered
    print("OK native syntax", len(names), "symbols,", len(operators), "expression tags inventoried", sorted(kinds))


def corpus(work):
    rules = set()
    count = 0
    log = work / "module.jsonl"
    for relative in ("tests/ast/ppmatch/projeto/loja.hbp", "contrib/hbtip/hbtip.hbp",
                     "contrib/hbhttpd/hbhttpd.hbp", "extras/hbxlsxml/hbxlsxml.hbp",
                     "extras/httpsrv/uhttpd.hbp", "contrib/xhb/xhb.hbp"):
        project = ROOT / relative
        profile = discover(project)
        for module in profile.modules:
            log.unlink(missing_ok=True)
            args = [module, *profile.options, *("-i" + str(p) for p in profile.includes), "-gh", "-q0"]
            run(work / "bindings", log, *args, "-o" + str(work / "observed.hrb"), cwd=project.parent)
            run(BIN / "harbour", *args, "-o" + str(work / "control.hrb"), cwd=project.parent)
            assert (work / "observed.hrb").read_bytes() == (work / "control.hrb").read_bytes()
            pending = {}
            with log.open("rb") as records:
                for line in records:
                    if not line.startswith(b'{"event":"syntax"'):
                        continue
                    item = json.loads(line)
                    for child in item["children"]:
                        del pending[child]
                    pending[item["id"]] = item["name"]
                    if item["rule"]:
                        rules.add(item["rule"])
            assert list(pending.values()) == ["Main"], (module, pending)
            count += 1
        print("OK syntax and HRBs", relative, count, "modules so far", flush=True)
    parser = (ROOT / "src/compiler/harbour.yyc").read_text()
    total = int(re.search(r"#define YYNRULES\s+(\d+)", parser)[1])
    print("Observed", len(rules), "distinct Bison reductions of", total, "numbered rules")
    print("Unobserved rule numbers", sorted(set(range(1, total + 1)) - rules))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        run("sh", "tests/ast/build-probe.sh", work, "--syntax", cwd=ROOT)
        check(work)
        corpus(work)
