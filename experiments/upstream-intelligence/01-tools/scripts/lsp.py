#!/usr/bin/env python3
"""Cliente de prova. Envia posições de controle e preserva respostas do servidor."""
import argparse
import asyncio
import json
import os
import time
from pathlib import Path
from urllib.parse import unquote


class Client:
    def __init__(self, process):
        self.process = process
        self.requests = 0
        self.progress = {}

    async def send(self, method, params, request_id=None):
        body = {"jsonrpc": "2.0", "method": method, "params": params}
        if request_id is not None:
            body["id"] = request_id
        payload = json.dumps(body).encode()
        payload = f"Content-Length: {len(payload)}\r\n\r\n".encode() + payload
        self.process.stdin.write(payload)
        await self.process.stdin.drain()

    async def receive(self):
        stream = self.process.stdout
        headers = {}
        while True:
            line = await stream.readline()
            if not line:
                raise EOFError("servidor fechou stdout")
            if not line.strip():
                break
            name, value = line.decode().split(":", 1)
            headers[name.lower()] = value.strip()
        payload = await stream.readexactly(int(headers["content-length"]))
        return json.loads(payload), len(payload)

    async def request(self, method, params):
        start = time.monotonic()
        self.requests += 1
        request_id = self.requests
        await self.send(method, params, request_id)
        while True:
            reply, size = await asyncio.wait_for(self.receive(), timeout=90)
            if "method" not in reply and reply.get("id") == request_id:
                value = reply.get("error", reply.get("result"))
                return value, {"ms": round(1000 * (time.monotonic() - start), 2), "bytes": size}
            if "id" in reply and "method" in reply:
                result = None if reply["method"] == "window/workDoneProgress/create" else []
                response = json.dumps({"jsonrpc": "2.0", "id": reply["id"], "result": result}).encode()
                self.process.stdin.write(f"Content-Length: {len(response)}\r\n\r\n".encode() + response)
                await self.process.stdin.drain()
            if reply.get("method") == "$/progress":
                params = reply["params"]
                self.progress[str(params["token"])] = params["value"]


def point(root, name, phrase, token, language):
    path = root / name
    source = path.read_text(errors="replace")
    (number, content), = [(i, line) for i, line in enumerate(source.splitlines()) if phrase in line]
    start = content.index(token, content.index(phrase))
    return (
        {"uri": path.as_uri(), "version": 1, "languageId": language, "text": source},
        {"textDocument": {"uri": path.as_uri()}, "position": {"line": number, "character": start + 1}},
    )


def summarize(value, root):
    if isinstance(value, list):
        return [summarize(item, root) for item in value]
    if isinstance(value, dict):
        return {key: summarize(item, root) for key, item in value.items() if key != "data"}
    if isinstance(value, str):
        return unquote(value).replace(root.as_uri() + "/", "").replace(str(root) + "/", "")
    return value


async def probe(options):
    root = options.root.resolve()
    arg = options.server
    if options.kind == "c":
        cases = [
            ("copy", "src/vm/itemapi.c", "void hb_itemCopy(", "hb_itemCopy"),
            ("trace-string", "src/vm/itemapi.c", '"hb_itemCopy()"', "hb_itemCopy"),
            ("thread", "src/vm/thread.c", "hb_itemCopy( pParam,", "hb_itemCopy"),
            ("seek", "src/rdd/dbcmd.c", "HB_FUNC( DBSEEK )", "DBSEEK"),
            ("seek-nub", "src/rdd/dbnubs.c", "HB_FUNC_TRANSLATE( __DBSEEK,", "DBSEEK )"),
            ("skip", "src/rdd/dbcmd.c", "HB_FUNC( DBSKIP )", "DBSKIP"),
            ("slot", "src/rdd/dbcmd.c", "if( SELF_SEEK(", "SELF_SEEK"),
            ("close", "src/rtl/hbproces.c", "void hb_fsCloseNonStdHandles(", "hb_fsCloseNonStdHandles"),
        ]
    else:
        cases = [
            ("choice", "main.prg", '? "choice=" + Choice()', "Choice"),
            ("public-choice", "other.prg", "RETURN Choice()", "Choice"),
            ("shared", "main.prg", "PICK LOCAL", "PICK"),
            ("removed", "main.prg", 'IIF( .T., "kept", Removed()', "Removed"),
            ("duplicate", "main.prg", "DOUBLE( Number()", "Number"),
            ("runtime", "main.prg", "hb_ExecFromArray( cName )", "cName"),
            ("profile", "profile.prg", "hb_mtvm()", "hb_mtvm"),
        ]
    started = time.monotonic()
    with options.log.open("wb") as log:
        process = await asyncio.create_subprocess_exec(
            *arg, cwd=root, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=log, limit=2**22,
        )
        client = Client(process)
        try:
            init, init_metric = await client.request("initialize", {
                "processId": os.getpid(), "rootUri": root.as_uri(),
                "capabilities": {"window": {"workDoneProgress": True}},
            })
            await client.send("initialized", {})
            if options.kind == "harbour":
                await client.send("workspace/didChangeConfiguration", {"settings": {
                    "search": {"exclude": {}}, "editor": {"wordBasedSuggestions": False},
                    "harbour": {"workspaceDepth": 1, "extraIncludePaths": [], "formatter": {}},
                }})
            positions = {}
            opened = set()
            for label, name, phrase, token in cases:
                document, positions[label] = point(root, name, phrase, token, options.kind)
                if name not in opened:
                    await client.send("textDocument/didOpen", {"textDocument": document})
                    opened.add(name)
            reference = {**positions[cases[0][0]], "context": {"includeDeclaration": False}}
            previous = None
            stable = 0
            polling = []
            for _ in range(45):
                value, metric = await client.request("textDocument/references", reference)
                polling.append({**metric, "count": len(value or [])})
                stable = stable + 1 if value == previous else 0
                previous = value
                indexing_complete = any(p.get("kind") == "end" for p in client.progress.values())
                if stable >= 3 and (indexing_complete or options.kind == "harbour"):
                    break
                await asyncio.sleep(0.7)
            setup_ms = round(1000 * (time.monotonic() - started))
            results = {}
            for label, position in positions.items():
                queries = [
                    ("textDocument/definition", position),
                    ("textDocument/references", {**position, "context": {"includeDeclaration": False}}),
                ]
                if options.kind == "c" and label in {"copy", "seek", "close"}:
                    queries.append(("textDocument/prepareCallHierarchy", position))
                entries = {}
                for method, params in queries:
                    value, metric = await client.request(method, params)
                    entries[method] = {"value": summarize(value, root), **metric}
                    if method.endswith("prepareCallHierarchy") and isinstance(value, list) and value:
                        for direction in ("incomingCalls", "outgoingCalls"):
                            calls, metric = await client.request(f"callHierarchy/{direction}", {"item": value[0]})
                            entries[direction] = {"value": summarize(calls, root), **metric}
                results[label] = entries
            if options.kind == "c":
                for symbol in ("HB_FUN_DBSEEK", "HB_FUN_DBSKIP"):
                    value, metric = await client.request("workspace/symbol", {"query": symbol})
                    results[symbol] = {"value": summarize(value, root), **metric}
            if options.kind == "c" and (stable < 3 or not indexing_complete):
                raise RuntimeError("índice C não confirmou conclusão e estabilidade")
            caps = init["capabilities"]
            return {
                "capabilities": {key: caps.get(key) for key in (
                    "definitionProvider", "referencesProvider", "callHierarchyProvider",
                    "workspaceSymbolProvider", "renameProvider",
                )},
                "initialize": init_metric, "setup_ms": setup_ms, "indexed_progress": client.progress,
                "stable": stable, "polling": polling, "results": results,
            }
        finally:
            if process.returncode is None:
                process.terminate()
            await process.wait()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=("c", "harbour"))
    parser.add_argument("root", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("server", nargs=argparse.REMAINDER)
    options = parser.parse_args()
    print(json.dumps(asyncio.run(probe(options)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
