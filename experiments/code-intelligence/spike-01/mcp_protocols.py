from pathlib import Path
import json,os,select,subprocess,sys
for method,params in [("server/discover",{}),("initialize",{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"spike","version":"1"}}),("initialize",{"protocolVersion":"2026-07-28","capabilities":{},"clientInfo":{"name":"spike","version":"1"}})]:
 proc=subprocess.Popen([sys.executable,str(Path(__file__).with_name("mcp_handshake.py")),'default'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 proc.stdin.write((json.dumps(dict(jsonrpc="2.0",id=1,method=method,params=params))+"\n").encode());proc.stdin.flush()
 ready,_,_=select.select([proc.stdout,proc.stderr],[],[],3)
 print(method, params.get('protocolVersion'), [(s.fileno(),os.read(s.fileno(),4096).decode()) for s in ready],flush=True)
 proc.terminate()
 proc.communicate(timeout=4)
