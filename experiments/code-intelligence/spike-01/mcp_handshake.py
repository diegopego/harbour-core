import os
from pathlib import Path
import select
import subprocess
import sys
import anyio
from mcp.server.mcpserver.server import MCPServer
from mcp.server.stdio import stdio_server

async def serve(explicit):
    server = MCPServer("minimal")
    streams = (anyio.wrap_file(sys.stdin), anyio.wrap_file(sys.stdout)) if explicit else ()
    async with stdio_server(*streams) as (r,w):
        low = server._lowlevel_server
        await low.run(r,w,low.create_initialization_options())

if len(sys.argv) == 2:
    anyio.run(serve, sys.argv[1] == "explicit")
else:
    for mode in ("default", "explicit"):
        cmd = [sys.executable, str(Path(__file__).resolve()), mode]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        proc.stdin.write(b'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"spike","version":"1"}}}\n')
        proc.stdin.flush()
        ready,_,_=select.select([proc.stdout,proc.stderr],[],[],4)
        print(mode, [(s.fileno(),os.read(s.fileno(),4096).decode()) for s in ready], flush=True)
        proc.terminate()
        proc.communicate(timeout=4)
