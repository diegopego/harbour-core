#!/bin/bash
# External cross-check only. Never imported by the package.
set -eu
d=$1
read -r folder table provider location addr base < <(python3 -B - "$d" <<'PY'
from pathlib import Path
import json,sys
p=json.loads((Path(sys.argv[1])/'clean.page').read_bytes())
r,=p['rows']
tab=r['entry']['marker']
dst=r['product_selection']
assert r['entry']['relocation']['offset']==176
print(Path(p['product']['path']).parent,tab['name'],dst['marker']['name'],
      '%016x'%r['entry']['location'],'%016x'%dst['address'],'%016x'%tab['value'])
PY
)
objdump -r "$folder/work/hbtest.o" | grep -E '^0+b0 +R_X86_64_64 +HB_FUN_MAIN_HVM$'
objdump -R "$folder/program" | grep -E "^$location +R_X86_64_RELATIVE .*0x$addr$"
nm "$folder/program" | grep -E "^$addr T HB_FUN_MAIN_HVM$"
nm "$folder/program" | grep -E "^$addr t $provider$"
nm "$folder/program" | grep -E "^$base d $table$"
