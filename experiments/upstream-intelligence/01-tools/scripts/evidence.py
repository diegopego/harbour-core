#!/usr/bin/env python3
"""Valida posições discriminantes e condensa as respostas, sem analisar Harbour."""
import json
import subprocess
import sys
import time
from pathlib import Path

root = Path(sys.argv[1]).resolve()
document = root / "source"
lines = {}

for name, expression, paths in (
    ("copy", r"\bhb_itemCopy\b", ["src", "include"]),
    ("seek", r"\b(SEEK|DBSEEK|dbSeek|SELF_SEEK|hb_ntxSeek|hb_dbfSeek)\b",
     ["src/rdd", "include/std.ch", "include/hbapirdd.h"]),
    ("generated", r"\bHB_FUN_DBSEEK\b", ["src", "include"]),
    ("close", r"\bhb_fsCloseNonStdHandles\b", ["src", "include"]),
):
    start = time.monotonic()
    raw = subprocess.check_output(
        ["rg", "--no-config", "--no-heading", "--no-ignore", "-g", "!**/obj/**",
         "-n", expression, *paths], cwd=document,
    )
    lines[name] = {"lines": len(raw.splitlines()), "bytes": len(raw),
                   "ms": round(1000 * (time.monotonic() - start), 2)}
    if name == "copy":
        assert b'src/vm/itemapi.c:1668:' in raw


def positions(result):
    return [
        f'{item["uri"]}:{item["range"]["start"]["line"] + 1}:{item["range"]["start"]["character"] + 1}'
        for item in (result or [])
    ]


def condensed(query):
    value = query["value"]
    if isinstance(value, list) and all("uri" in item and "range" in item for item in value):
        value = positions(value)
    return {"ms": query["ms"], "bytes": query["bytes"], "value": value}


c = {}
copy = {}
callers = {}
for profile in ("st", "mt"):
    data = json.loads((root / profile / "clangd.json").read_text())
    queries = data["results"]
    result = queries["copy"]
    assert data["stable"] >= 3
    assert any(status["kind"] == "end" for status in data["indexed_progress"].values())
    refs = result["textDocument/references"]
    callers[profile] = {
        f'{source["uri"]}:{source["selectionRange"]["start"]["line"] + 1} {source["name"]}'
        for call in result["incomingCalls"]["value"]
        for source in [call["from"]]
    }
    copy[profile] = set(positions(refs["value"]))
    assert not any(ref.startswith("src/vm/itemapi.c:1668:") for ref in copy[profile])
    assert queries["trace-string"]["textDocument/references"]["value"] in ([], None)
    controls = {}
    for label in ("trace-string", "thread", "seek", "seek-nub", "skip", "slot", "close"):
        controls[label] = {
            method: condensed(reply) if not isinstance(reply["value"], list) or len(reply["value"]) <= 10
            else {"ms": reply["ms"], "bytes": reply["bytes"], "count": len(reply["value"])}
            for method, reply in queries[label].items()
        }
    c[profile] = {
        "setup_ms": data["setup_ms"], "polling": data["polling"],
        "copy": {**condensed(result["textDocument/definition"]),
                 "refs": len(copy[profile]), "refs_ms": refs["ms"], "refs_bytes": refs["bytes"],
                 "incoming_calls": len(result["incomingCalls"]["value"]),
                 "outgoing_calls": result["outgoingCalls"]["value"]},
        "queries": controls,
        "workspace_symbols": {name: queries[name] for name in ("HB_FUN_DBSEEK", "HB_FUN_DBSKIP")},
    }

assert copy["st"] <= copy["mt"]
delta = sorted(copy["mt"] - copy["st"])
assert any(ref.startswith("src/vm/thread.c:1253:") for ref in delta)
c["mt_only"] = delta
c["callers"] = {
    "both_profiles": sorted(callers["st"] & callers["mt"]),
    "st_only": sorted(callers["st"] - callers["mt"]),
    "mt_only": sorted(callers["mt"] - callers["st"]),
}

harbour = json.loads((root / "harbour-lsp.json").read_text())
harbour["results"] = {
    label: {method: condensed(value) for method, value in queries.items()}
    for label, queries in harbour["results"].items()
}
definitions = harbour["results"]["choice"]["textDocument/definition"]["value"]
assert any(item.startswith("main.prg:13:") for item in definitions)
assert any(item.startswith("other.prg:1:") for item in definitions)
assert not harbour["results"]["shared"]["textDocument/definition"]["value"]
print(json.dumps({"text_search": lines, "clangd": c, "harbour_lsp": harbour}, indent=2))
