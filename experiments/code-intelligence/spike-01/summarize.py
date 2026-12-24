import collections
import json
import pathlib
import re
import statistics
import sys
from urllib.parse import unquote, urlparse

p = pathlib.Path(sys.argv[1])
def load(name):
    return json.loads((p / f"{name}.json").read_text())

def stats(rows):
    if not rows:
        return {}
    return dict(n=len(rows), bytes=sum(r["bytes"] for r in rows),
                sum_ms=round(sum(r["ms"] for r in rows), 3),
                median_ms=round(statistics.median(r["ms"] for r in rows), 3))

def key(path, line):
    return path.split("/source/",1)[-1], line

def loc(value):
    return key(unquote(urlparse(value["uri"]).path), value["range"]["start"]["line"]+1)

base = load("baseline")
out = {"text": {c:{**stats(v["operations"]),
                   "files_with_matches":v["distinct_hit_files"],
                   "lines":sum(r["lines"] for r in v["operations"])} for c,v in base.items()}}
lsp, ser = {}, {}
for tag in ["lsp-cold", "lsp-warm"]:
    r = load(tag)
    rows = r["records"]
    lsp[tag] = {c:stats([x for x in rows if x.get("case")==c]) for c in base}
    lsp[tag]["total"] = stats([x for x in rows if x.get("case")])
    lsp[tag]["index_ms"] = r["index_ms"]
    lsp[tag]["diagnostics"] = dict(collections.Counter(str(d["severity"])
        for group in r["diagnostics"].values() for d in group))
    lookup = {x["label"]:x for x in rows if x["method"] == "textDocument/references"}
    value = lookup["item_copy"]
    refs = {loc(v) for v in value["response"]["result"]}
    lsp[tag]["item_copy"] = {**stats([value]),
        "refs":len(refs), "files":len(set(path for path,_ in refs))}
    lsp[tag]["item_copy_locations"] = sorted(refs)
for tag in ["serena-tools", "serena-tuned"]:
    r = load(tag)
    rows = [x for x in r["records"] if "bytes" in x]
    ser[tag] = {c:stats([x for x in rows if x["case"]==c]) for c in base}
    ser[tag]["total"] = stats(rows)
    ser[tag]["errors"] = sum("error" in x["response"] for x in rows)
    ser[tag]["unavailable"] = sum(x.get("unavailable",False) for x in r["records"])

v = next(x for x in load("serena-tools")["records"]
         if x["label"]=="hb_itemCopy" and x["tool"]=="find_referencing_symbols")
payload = json.loads(v["response"]["result"])
refs = {(file,int(line)+1) for file, groups in payload.items() for group in groups.values()
        for item in group for line in re.findall(r"(?m)^\s*>\s*(\d+):",item.get("content_around_reference",""))}
ser["serena-tools"]["item_copy"] = {**stats([v]), "marked_locations":len(refs), "files":len(payload)}
ser["serena-tools"]["item_copy_locations"] = sorted(refs)
lsp_refs = set(tuple(x) for x in lsp["lsp-warm"]["item_copy_locations"])
raw = (p / "C2-1.txt").read_text(errors="replace")
text_refs = {(file,int(line)) for file,line in re.findall(r"(?m)^([^:\n]+):(\d+):",raw)}
selected = [("src/vm/arrays.c",433),("src/vm/hashes.c",1129),
            ("src/vm/memvars.c",274),("src/compiler/hbcmplib.c",199)]
out["item_copy_comparison"] = dict(raw_rg_locations=len(text_refs),shared_lsp_serena=len(lsp_refs & refs),
  only_lsp=len(lsp_refs-refs),only_serena=len(refs-lsp_refs),shared_lsp_rg=len(lsp_refs&text_refs),
  sample=[dict(path=k[0],line=k[1],rg=k in text_refs,lsp=k in lsp_refs,serena=k in refs) for k in selected[:3]])
out["lsp"],out["serena"] = lsp,ser
print(json.dumps(out,indent=2))
