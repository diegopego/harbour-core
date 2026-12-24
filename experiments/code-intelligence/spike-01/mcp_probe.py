import json
import os
import queue
import subprocess
import threading
from pathlib import Path
import sys
import time


root, server, out = map(Path, sys.argv[1:])
cases = [
    ("C1", "HB_FUN_DBSEEK", "src/rdd/dbcmd.c"),
    ("C1", "RDDFUNCS/seek", "include/hbapirdd.h"),
    ("C1", "hb_cdxSeek", "src/rdd/dbfcdx/dbfcdx1.c"),
    ("C2", "hb_itemCopy", "src/vm/itemapi.c"),
    ("C3", "hb_vmPlus", "src/vm/hvm.c"),
    ("C3", "HB_P_PLUS", "include/hbpcode.h"),
    ("C4", "hb_gcCollectAll", "src/vm/garbage.c"),
    ("C5", "RDDFUNCS", "include/hbapirdd.h"),
    ("C5", "hb_rddInheritEx", "src/rdd/workarea.c"),
    ("A1", "HB_FUN_GETE", "src/rtl/gete.c"),
    ("A2", "HB_FUN__GETFUNCTABLE", "src/rdd/dbfcdx/dbfcdx1.c"),
    ("A2", "HB_FUN_DBFNTX_GETFUNCTABLE", "src/rdd/dbfntx/dbfntx1.c"),
    ("A3", "HB_ISNIL", "src/rdd/dbcmd.c"),
    ("A4", "SUPER_SEEK", "include/hbapirdd.h"),
    ("A5", "hb_compExprNewPlus", "src/compiler/obj/linux/gcc/harboury.c"),
    ("A6", "GetLastError", "src/rtl/filesys.c"),
]
data = {}
records = []
def run():
    command = [str(server), "start-mcp-server", "--context=codex", "--project", str(root),
               "--transport", "stdio", "--enable-web-dashboard", "false",
               "--enable-gui-log-window", "false", "--mode", "interactive"]
    env = {**os.environ, "SERENA_USAGE_REPORTING": "false"}
    messages = queue.Queue()
    with out.with_suffix(".log").open("w") as log:
        proc = subprocess.Popen(command, cwd=root, env=env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=log)
        def reader():
            for line in proc.stdout:
                try:
                    messages.put((json.loads(line), len(line)))
                except ValueError:
                    messages.put(({"invalid_packet": line.decode(errors="replace")}, len(line)))
            messages.put((None, 0))
        threading.Thread(target=reader, daemon=True).start()
        counter = 0
        def send(payload):
            proc.stdin.write(json.dumps({"jsonrpc":"2.0", **payload}).encode()+b"\n")
            proc.stdin.flush()
        def rpc(method, params):
            nonlocal counter
            counter += 1
            begin = time.perf_counter()
            send({"id":counter,"method":method,"params":params})
            deadline = begin + 35
            while True:
                packet, size = messages.get(timeout=max(0, deadline-time.perf_counter()))
                if packet is None or "invalid_packet" in packet:
                    raise RuntimeError(repr(packet))
                if packet.get("id") == counter:
                    return packet, size, (time.perf_counter()-begin)*1000
                if "id" in packet and "method" in packet:
                    send({"id":packet["id"],"error":{"code":-32601,"message":"unsupported"}})
        try:
            init, size, data["init_ms"] = rpc("initialize", {
                "protocolVersion":"2025-06-18","capabilities":{},
                "clientInfo":{"name":"harbour-spike01","version":"1"},
            })
            data["init"] = init
            data["init_bytes"] = size
            send({"method":"notifications/initialized","params":{}})
            listing, data["tools_bytes"], data["tools_ms"] = rpc("tools/list", {})
            tools = listing["result"]["tools"]
            data["tools"] = tools
            exposed = {t["name"] for t in tools}

            def call(case, label, tool, **args):
                if tool not in exposed:
                    records.append(dict(case=case,label=label,tool=tool,unavailable=True))
                    return
                # Sanity check the installed server's schema.
                schema = next(t["inputSchema"] for t in tools if t["name"] == tool)
                assert set(args) <= set(schema["properties"]), (tool, schema)
                response, size, ms = rpc("tools/call", {"name":tool,"arguments":args})
                records.append(dict(case=case,label=label,tool=tool,args=args,
                                    ms=ms,bytes=size,response=response))
            call("setup", "initial", "initial_instructions")
            call("setup", "overview", "get_symbols_overview", relative_path="src/vm/itemapi.c",
                       depth=0, max_answer_chars=60000)
            for case, symbol, file in cases:
                call(case, symbol, "find_symbol", name_path_pattern=symbol,
                           relative_path=file, include_body=False, max_answer_chars=60000)
                call(case, symbol, "find_referencing_symbols", name_path=symbol,
                           relative_path=file, max_answer_chars=120000)
            call("C1", "slot", "find_implementations", name_path="RDDFUNCS/seek",
                       relative_path="include/hbapirdd.h")
            call("C1", "rule", "search_for_pattern", substring_pattern=r"#command SEEK",
                       relative_path="include/std.ch", restrict_search_to_code_files=False)
            call("C1", "find", "find_file", file_mask="dbfcdx1.c", relative_path="src/rdd")
            call("C1", "prg-symbol", "get_symbols_overview", relative_path="utils/hbtest/hbtest.prg")
            call("memory", "list", "list_memories")
            call("memory", "read", "read_memory", memory_name="spike-proof")
            call("memory", "write", "write_memory", memory_name="spike-unexpected",
                       content="Sem efeitos no modo somente leitura.")
        finally:
            proc.stdin.close()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=5)
try:
    run()
finally:
    data["records"] = records
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2))
