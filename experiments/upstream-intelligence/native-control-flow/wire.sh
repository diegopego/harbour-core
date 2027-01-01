#!/bin/bash
set -euo pipefail
d=$1
pkg=$d/p/lib/hbci/current
n=$(dirname "$0")
proof=$n/../s4-archive-evidence/proof.json
python3 -c 'import json,sys
s=json.load(open(sys.argv[1]))["extract"]["product_selection"]
assert s["member"]["tag"]==s["anchor"]["size"]==1903967291919501696' "$proof"
b=$(python3 -c 'import json,sys
print(next(r["build"] for r in map(json.loads,open(sys.argv[1])) if r["case"]=="original" and "build" in r))' "$d/panel.jsonl")
args=("$PWD/utils/hbtest" "$d/original-panel" core "$b" hbtest.prg 111 4)
"$d/client" "$d/p/bin/hbci" "${args[@]}" >"$d/raw"
python3 "$pkg/archive_wire.py" pack "${args[@]}" <"$d/raw" | node "$n/wire.js" "$proof" |
    python3 "$pkg/archive_wire.py" unpack "${args[@]}" >"$d/exact"
python3 "$pkg/product_guard.py" "${args[@]}" <"$d/exact"
python3 - "$d/exact" "$d/bad" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]))
s=p['rows'][0]['product_selection']
v=s['member']['tag']
print(v,int(float(v)))
s['member']['tag']=s['anchor']['size']=int(float(v)) if v!=int(float(v)) else v+1
json.dump(p,open(sys.argv[2],'w'))
PY
if python3 "$pkg/product_guard.py" "${args[@]}" <"$d/bad"; then exit 1; fi
