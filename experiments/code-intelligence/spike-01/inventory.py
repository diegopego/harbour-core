from collections import Counter, defaultdict
from pathlib import Path
import json
import subprocess
import sys

root = Path(sys.argv[1])
tracked = subprocess.check_output(["git","ls-files","-z"],cwd=root).decode().split("\0")[:-1]
bytes_by_ext = Counter()
lines_by_ext = Counter()
files_by_ext = Counter()
areas = defaultdict(Counter)
sources = {".c",".h",".prg",".ch",".hbx",".hbp",".hbc",".y",".yyc",".yyh",".cpp",".hpp",".cc",".asm",".s"}
for file in tracked:
    f = root / file
    ext = f.suffix.lower() or "(sem extensão)"
    content = f.read_bytes()
    files_by_ext[ext] += 1
    bytes_by_ext[ext] += len(content)
    if ext in sources:
        lines_by_ext[ext] += len(content.splitlines())
    elements = Path(file).parts
    group = "/".join(elements[:2]) if elements[0]=="src" else elements[0] if len(elements)>1 else "(raiz)"
    areas[group][ext] += 1
print(json.dumps(dict(total=len(tracked),total_bytes=sum(bytes_by_ext.values()),
     source_bytes=sum(bytes_by_ext[s] for s in sources),source_lines=sum(lines_by_ext.values()),
     by_extension={s:[c,bytes_by_ext[s],lines_by_ext.get(s)] for s,c in files_by_ext.most_common()},
     directories={k:dict(v) for k,v in sorted(areas.items())}),indent=2))
