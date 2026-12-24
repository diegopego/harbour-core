#!/usr/bin/env python3
"""Sonda MCP com o SDK do Serena e servidor em loopback."""
import asyncio
import json
import os
import sys
import socket
import subprocess
import time

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main():
    os.environ["SERENA_USAGE_REPORTING"] = "false"
    start = time.monotonic()
    with socket.socket() as socket_probe:
        socket_probe.bind(("127.0.0.1", 0))
        port = socket_probe.getsockname()[1]
    process = await asyncio.create_subprocess_exec(
        sys.argv[1], "start-mcp-server", "--project", sys.argv[2], "--context", "codex",
        "--mode", "one-shot", "--agent-interface", "tools", "--headless",
        "--transport", "streamable-http", "--host", "127.0.0.1", "--port", str(port),
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
    )
    try:
        for _ in range(60):
            try:
                _, peer = await asyncio.open_connection("127.0.0.1", port)
                peer.close()
                await peer.wait_closed()
                break
            except OSError:
                await asyncio.sleep(0.1)
        async with streamable_http_client(f"http://127.0.0.1:{port}/mcp") as (read, write):
            async with ClientSession(read, write) as session:
                print("init", file=sys.stderr, flush=True)
                capability = await session.initialize()
                print("protocol", capability.protocol_version, file=sys.stderr, flush=True)
                available = await session.list_tools()
                print("listed", len(available.tools), file=sys.stderr, flush=True)
                data = {"setup_ms": round(1000 * (time.monotonic() - start)), "queries": {}}
                for label, tool, arguments in (
                    ("item", "find_symbol", {"name_path_pattern": "hb_itemCopy", "relative_path": "src/vm/itemapi.c"}),
                    ("seek", "find_symbol", {"name_path_pattern": "HB_FUN_DBSEEK", "relative_path": "src/rdd/dbcmd.c"}),
                    ("skip", "find_symbol", {"name_path_pattern": "HB_FUN_DBSKIP", "relative_path": "src/rdd/dbcmd.c"}),
                    ("refs", "find_referencing_symbols", {"name_path": "hb_itemCopy", "relative_path": "src/vm/itemapi.c"}),
                ):
                    start = time.monotonic()
                    reply = await session.call_tool(tool, arguments)
                    value = reply.model_dump(mode="json", by_alias=True, exclude_none=True)
                    data["queries"][label] = {"value": value, "ms": round(1000 * (time.monotonic() - start), 2),
                                              "bytes": len(reply.model_dump_json(by_alias=True).encode())}
                print(json.dumps(data, indent=2), flush=True)

    finally:
        process.terminate()
        await asyncio.wait_for(process.wait(), timeout=5)


asyncio.run(main())
