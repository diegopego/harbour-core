"""Project raw evidence into small per-investigation responses."""
import json
from pathlib import Path
import sys
from urllib.parse import urlparse

results, probes = map(Path,sys.argv[1:])
lsp = json.loads((results / "lsp-warm.json").read_text())
def locations(label, method):
    r = next(r for r in lsp["records"]
             if (r["label"], r["method"]) == (label, method))
    return [(urlparse(v["uri"]).path.split("/source/",1)[-1],
             v["range"]["start"]["line"]+1)
            for v in r["response"]["result"]]

def lines(file, needle):
    return [(i,s.strip()) for i,s in enumerate((probes/file).read_text().splitlines(),1) if needle in s]

rdd = json.loads((results / "rdd-ast.json").read_text())
out = {
  "C1": {"ppo_dbseek":lines("seek.ppo","dbSeek"),"macro":locations("self_seek","textDocument/definition"),
         "slots":[[x["translation_unit"],x["functions"]] for x in rdd["results"]]},
  "C2": {"decl":locations("item_copy","textDocument/declaration"),
         "refs":locations("item_copy","textDocument/references"),
         "runtime":lines("item-run.txt","LIFETIME")},
  "C3": {"opcode":lines("plus_verbose.c","HB_P_PLUS"),"real_C":lines("plus_real.c","hb_xvmPlus"),
         "vm":locations("plus_opcode","textDocument/definition"),"runtime":lines("plus-run.txt","ADD")},
  "C4": {"collect_refs":locations("collect","textDocument/references"),
         "runtime":lines("cycle-run.txt","ROOTED")+lines("cycle-run.txt","UNREACHABLE")},
  "C5": {"slot_count":rdd["number_of_fields"],"seek_index":rdd["seek_index"],
         "abi_probe":lines("layout.txt","RDDFUNCS")},
}
for case,evidence in out.items():
    print(json.dumps({"case":case,**evidence}, ensure_ascii=False,separators=(",",":")))
