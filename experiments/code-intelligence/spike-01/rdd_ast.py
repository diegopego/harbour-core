"""Extract fixed table entries from Clang's typed AST for the recorded profile."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
cdb = json.loads((root / "compile_commands.json").read_text())
entries = {Path(e["file"]).relative_to(root).as_posix():e for e in cdb}

def flatten(node):
    yield node
    for child in node.get("inner", []):
        yield from flatten(child)

def ast(path, name):
    entry = entries[path]
    argv = entry["arguments"]
    cmd = ["clang", *(a for a in argv[1:] if a != "-c" and not a.startswith("-o")),
           "-w", "-fsyntax-only", "-Xclang", "-ast-dump=json", "-Xclang", f"-ast-dump-filter={name}"]
    run = subprocess.run(cmd, cwd=entry["directory"], capture_output=True, check=True)
    text = run.stdout.decode()
    decoder = json.JSONDecoder()
    while text.strip():
        obj, end = decoder.raw_decode(text.lstrip())
        yield obj
        text = text.lstrip()[end:]

def table(path, name, fields):
    var = next(n for n in ast(path, name) if n["kind"] == "VarDecl" and n["name"] == name)
    values = next(n["inner"] for n in flatten(var) if n["kind"] == "InitListExpr")
    assert len(values) == len(fields), (path, len(values), len(fields))
    result = {}
    for field, value in zip(fields, values):
        refs = [n["referencedDecl"]["name"] for n in flatten(value) if n["kind"] == "DeclRefExpr"
                and n["referencedDecl"]["kind"] == "FunctionDecl"]
        if refs:
            result[field] = {"functions":refs,"location":value.get("range",{}).get("begin",{})}
    return result

cdx = "src/rdd/dbfcdx/dbfcdx1.c"
rdd = next(n for n in ast(cdx, "_RDDFUNCS")
           if n["kind"] == "RecordDecl" and n.get("completeDefinition"))
fields = [n["name"] for n in rdd["inner"] if n["kind"] == "FieldDecl"]
cases = [(cdx, "cdxTable","hb_cdxSeek"),
         ("src/rdd/dbfcdx/sixcdx1.c", "cdxTable","hb_cdxSeek"),
         ("src/rdd/dbfntx/dbfntx1.c","ntxTable","hb_ntxSeek"),
         ("src/rdd/dbfnsx/dbfnsx1.c","nsxTable","hb_nsxSeek"),
         ("src/rdd/dbf1.c","dbfTable",None)]
results = []
for path,name,expected in cases:
    entries_for_table = table(path,name,fields)
    edge = entries_for_table.get("seek", {"functions": []})
    assert edge["functions"] == ([expected] if expected else []), edge
    results.append(dict(translation_unit=path,table=name,slot="seek",
                        static_function_slots=len(entries_for_table),**edge))
print(json.dumps(dict(number_of_fields=len(fields), seek_index=fields.index("seek"), results=results),indent=2))
