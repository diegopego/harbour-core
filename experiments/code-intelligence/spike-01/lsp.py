import argparse
import json
import os
from pathlib import Path
import queue
import subprocess
import threading
import time

parser = argparse.ArgumentParser()
parser.add_argument("root", type=Path)
parser.add_argument("clangd")
parser.add_argument("output", type=Path)
parser.add_argument("--jobs", type=int, default=4)
parser.add_argument("--index-timeout", type=float, default=180)
args = parser.parse_args()
root = args.root.resolve()
out = args.output
start = time.perf_counter()
events = queue.Queue()
records = []
pending = {}
progress = []
diagnostics = {}
negotiated_encoding = "utf-16"
with out.with_suffix(".log").open("wb") as log:
    proc = subprocess.Popen(
        [args.clangd, "--background-index", "--log=verbose", f"-j={args.jobs}",
         f"--compile-commands-dir={root}"],
        cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log,
    )

def elapsed():
    return round((time.perf_counter() - start) * 1000, 3)

def reader():
    try:
        while True:
            headers = {}
            while (line := proc.stdout.readline()).strip():
                key, value = line.decode().strip().split(":", 1)
                headers[key.lower()] = value.strip()
            if not line:
                break
            data = proc.stdout.read(int(headers["content-length"]))
            events.put((json.loads(data), len(data)))
    finally:
        events.put((None, 0))

def send(packet):
    data = json.dumps({"jsonrpc": "2.0", **packet}).encode()
    proc.stdin.write(f"Content-Length: {len(data)}\r\n\r\n".encode() + data)
    proc.stdin.flush()

def receive(deadline):
    remaining = max(0, deadline - time.perf_counter())
    packet, size = events.get(timeout=remaining)
    if packet is None:
        raise RuntimeError(f"clangd terminou: {proc.poll()}")
    method = packet.get("method")
    if method == "$/progress":
        progress.append([elapsed(), packet["params"]])
    elif method == "textDocument/publishDiagnostics":
        diagnostics[packet["params"]["uri"]] = packet["params"]["diagnostics"]
    if method and "id" in packet:
        send({"id": packet["id"], "result": None})
    if not method and "id" in packet:
        pending[packet["id"]] = (packet, size)

def request(method, params, case=None, label=None):
    request_id = len(records) + 1
    begin = elapsed()
    send({"id": request_id, "method": method, "params": params})
    deadline = time.perf_counter() + 45
    while request_id not in pending:
        receive(deadline)
    packet, size = pending.pop(request_id)
    records.append(dict(case=case, label=label, method=method, params=params,
                        ms=round(elapsed() - begin, 3), bytes=size, response=packet))
    return packet.get("result")

def notify(method, params):
    send({"method": method, "params": params})

opened = {}
skipped = []
def document(path):
    if path not in opened:
        text = (root / path).read_text(errors="replace")
        uri = (root / path).as_uri()
        language = {".ch": "harbour", ".prg": "harbour"}.get(Path(path).suffix, "c")
        notify("textDocument/didOpen", {"textDocument": {
            "uri": uri, "languageId": language, "version": 1, "text": text,
        }})
        opened[path] = (uri, text)
    return opened[path]

def index_finished():
    return any(msg["value"]["kind"] == "end" and
               "index" in str(msg["token"]).lower()
               for _, msg in progress)

threading.Thread(target=reader, daemon=True).start()
try:
    init = request("initialize", {"processId": os.getpid(), "rootUri": root.as_uri(),
                     "capabilities": {"window": {"workDoneProgress": True},
                     "textDocument": {"documentSymbol": {"hierarchicalDocumentSymbolSupport": True}}}})
    negotiated_encoding = init["capabilities"].get("positionEncoding", "utf-16")
    assert negotiated_encoding == "utf-16", negotiated_encoding
    notify("initialized", {})
    document("src/vm/itemapi.c")
    deadline = time.perf_counter() + args.index_timeout
    while not index_finished():
        try:
            receive(deadline)
        except queue.Empty:
            break
    index_ms = elapsed()
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    for name, tests in cases.items():
        for label, path, needle, token in tests:
            if not (root / path).exists():
                skipped.append([label, "file missing"])
                continue
            uri, text = document(path)
            for line, source_line in enumerate(text.splitlines()):
                if needle in source_line:
                    relative = needle.find(token)
                    offset = source_line.index(needle) + relative
                    assert relative >= 0
                    character = len(source_line[:offset].encode("utf-16-le")) // 2
                    break
            else:
                skipped.append([label, "anchor missing"])
                continue
            params = {"textDocument": {"uri": uri},
                      "position": {"line": line, "character": character}}
            for method in ("definition", "declaration", "references", "hover",
                           "typeDefinition", "implementation", "prepareCallHierarchy"):
                data = params if method != "references" else {**params, "context": {"includeDeclaration": False}}
                result = request("textDocument/" + method, data, name, label)
                if method == "prepareCallHierarchy" and result:
                    for direction in ("incomingCalls", "outgoingCalls"):
                        request("callHierarchy/" + direction, {"item": result[0]}, name, label)
            if label in {"dbseek", "item_copy", "generated_parser", "prg_boundary"}:
                request("textDocument/documentSymbol", {"textDocument": {"uri": uri}}, name, label)
    for query in ["hb_itemCopy", "HB_FUN_DBSEEK", "hb_cdxSeek", "hb_gcCollectAll",
                  "RDDFUNCS", "HB_FUN__GETFUNCTABLE", "HB_FUN_GETE", "SEEK"]:
        request("workspace/symbol", {"query": query}, "workspace", query)
    request("shutdown", None)
    notify("exit", None)
    proc.wait(timeout=10)
finally:
    if proc.poll() is None:
        proc.terminate()
        proc.wait(timeout=10)
    out.write_text(json.dumps(dict(index_ms=locals().get("index_ms"), complete=index_finished(),
                                  progress=progress, diagnostics=diagnostics,
                                  skipped=skipped, records=records), indent=2))
