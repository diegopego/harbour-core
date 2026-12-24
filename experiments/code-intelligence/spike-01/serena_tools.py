import json
import logging
import os
from pathlib import Path
import sys
import time

os.environ["SERENA_USAGE_REPORTING"] = "false"
from serena.mcp import SerenaMCPFactory

root, out = map(Path, sys.argv[1:])
logging.basicConfig(level=logging.INFO)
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
data = {"transport": "Serena native tools via apply_ex", "records": []}

def run():
    start = time.perf_counter()
    factory = SerenaMCPFactory(transport="stdio", context="codex", project=str(root))
    server = factory.create_mcp_server(enable_web_dashboard=False, enable_gui_log_window=False)
    try:
        data["init_ms"] = (time.perf_counter()-start)*1000
        tools = {tool.get_name():tool for tool in factory.agent.get_exposed_tool_instances()}
        data["tools"] = sorted(tools)
        names = set(tools)

        def call(case, label, tool, **args):
            record = dict(case=case,label=label,tool=tool,args=args)
            if tool not in names:
                data["records"].append({**record,"unavailable":True})
                return
            start = time.perf_counter()
            try:
                result = tools[tool].apply_ex(log_call=True, catch_exceptions=False, **args)
                response = {"result":result}
            except Exception as exc:
                response = {"error":repr(exc)}
            size = len(json.dumps(response, ensure_ascii=False, separators=(",",":")).encode())
            data["records"].append({**record,"response":response,"bytes":size,
                                    "ms":(time.perf_counter()-start)*1000})

        if os.environ.get("SPIKE_TUNED") == "1":
            call("C1", "header-overview", "get_symbols_overview", relative_path="include/hbapirdd.h",
                 depth=1, max_answer_chars=50000)
            call("C1", "slot-leaf", "find_symbol", name_path_pattern="seek",
                 relative_path="include/hbapirdd.h")
            call("C1", "slot-leaf", "find_implementations", name_path="seek",
                 relative_path="include/hbapirdd.h")
            call("C2", "declaration", "find_declaration", regex=r"(hb_itemCopy)\( hb_stackReturnItem\(\), pItem \)",
                 relative_path="src/vm/itemapi.c")
            call("C3", "hb_vmPlus[1]", "find_referencing_symbols", name_path="hb_vmPlus[1]",
                 relative_path="src/vm/hvm.c")
            call("A5", "parser-file", "get_symbols_overview",
                 relative_path="src/compiler/obj/linux/gcc/harboury.c",
                 depth=0, max_answer_chars=20000)
            return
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
        factory.agent.on_shutdown()
try:
    run()
finally:
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2))
