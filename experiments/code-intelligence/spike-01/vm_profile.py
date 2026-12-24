"""Verify a known C reference that depends on the profile of hvmall.c."""
from pathlib import Path
import json
import subprocess
import sys

root = Path(sys.argv[1]).resolve()
db = json.loads((root / "compile_commands.json").read_text())
out = []
for e in db:
    if e["file"] != str(root / "src/vm/hvmall.c"):
        continue
    flags = e["arguments"]
    cmd = [arg for arg in flags if arg != "-c" and not arg.startswith("-o")]
    result = subprocess.run([*cmd, "-E"], cwd=e["directory"], check=True, capture_output=True)
    out.append({"directory":str(Path(e["directory"]).relative_to(root)),
                "defines":[arg for arg in flags if arg.startswith("-D")],
                "has_thread_ref":b"hb_itemCopy( pState->pResult, pReturn );" in result.stdout})
assert len(out) == 2 and sum(x["has_thread_ref"] for x in out) == 1
print(json.dumps(out, indent=2))
