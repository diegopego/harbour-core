#!/usr/bin/env python3
"""Consulta fatos emitidos pelo Clang a partir das receitas capturadas."""
import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("control", type=Path)
args = parser.parse_args()
control = args.control.resolve()
env = {"HOME": str(control / "home"), "PATH": "/usr/bin:/bin", "LC_ALL": "C"}


def commands(profile):
    entries = json.loads((control / profile / "compile_commands.json").read_text())
    return {str(Path(row["file"]).relative_to(control / "source")): row for row in entries}


def invoke(row, program, *flags):
    arguments = [
        argument for argument in row["arguments"][1:]
        if argument != "-c" and not argument.startswith("-o")
    ]
    return subprocess.check_output([program, *arguments, *flags], cwd=row["directory"], env=env)


def ast(row, symbol):
    start = time.monotonic()
    raw = invoke(row, "/usr/bin/clang", "-fsyntax-only", "-Xclang", "-ast-dump=json",
                 "-Xclang", f"-ast-dump-filter={symbol}")
    rest = raw.decode().strip()
    values = []
    while rest:
        value, end = json.JSONDecoder().raw_decode(rest)
        values.append(value)
        rest = rest[end:].lstrip()
    return values, {"bytes": len(raw), "ms": round(1000 * (time.monotonic() - start), 2)}


def walk(node):
    yield node
    for child in node.get("inner", []):
        yield from walk(child)


st = commands("st")
ntx = "src/rdd/dbfntx/dbfntx1.c"
records, metrics = ast(st[ntx], "_RDDFUNCS")
record, = [node for node in records if node["kind"] == "RecordDecl" and node.get("completeDefinition")]
fields = [node["name"] for node in record["inner"] if node["kind"] == "FieldDecl"]
index = fields.index("seek")
tables = {}
for name, source, target in (
    ("ntxTable", ntx, "hb_ntxSeek"),
    ("dbfTable", "src/rdd/dbf1.c", None),
    ("waTable", "src/rdd/workarea.c", "hb_waUnsupported_BVB"),
):
    values, metric = ast(st[source], name)
    declaration, = [node for node in values if node["kind"] == "VarDecl" and node["name"] == name]
    initializer, = [node for node in declaration["inner"] if node["kind"] == "InitListExpr"]
    assert len(initializer["inner"]) == len(fields)
    slot = initializer["inner"][index]
    refs = [node["referencedDecl"]["name"] for node in walk(slot) if node["kind"] == "DeclRefExpr"]
    casts = [node["castKind"] for node in walk(slot) if "castKind" in node]
    assert refs == ([target] if target else [])
    if target is None:
        assert "NullToPointer" in casts
    tables[name] = {"source": source, "line": declaration["loc"]["line"],
                    "refs": refs, "casts": casts, **metric}

preprocessed = {}
for profile in ("st", "mt"):
    entry = commands(profile)["src/vm/hvmall.c"]
    source = invoke(entry, "/usr/bin/gcc", "-E")
    thread_call = bool(re.search(rb"hb_itemCopy\(\s*pParam,\s*hb_itemUnRef\(\s*pParam\s*\)", source))
    assert thread_call == (profile == "mt")
    preprocessed[profile] = {"mt_call": thread_call, "bytes": len(source)}

for name in ("HB_FUN_DBSEEK", "HB_FUN_DBSKIP"):
    values, metric = ast(st["src/rdd/dbcmd.c"], name)
    definition, = [node for node in values if node["name"] == name and node["kind"] == "FunctionDecl"]
    assert any(node["kind"] == "CompoundStmt" for node in definition["inner"])
    preprocessed[name] = {"definition": definition["loc"]["expansionLoc"]["line"], **metric}

source = invoke(st["src/rtl/hbproces.c"], "/usr/bin/gcc", "-E")
count = len(re.findall(rb"hb_fsCloseNonStdHandles\(\s*\);", source))
assert count == 1
print(json.dumps({"seek_field": {"index_0": index, "fields": len(fields), **metrics},
                  "tables": tables, "preprocessed": preprocessed,
                  "hbproces_active_calls": count}, indent=2))
