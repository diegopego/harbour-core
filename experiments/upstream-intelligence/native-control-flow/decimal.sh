#!/bin/bash
set -euo pipefail
n=$(realpath "$(dirname "$0")")
d=$1
pkg=$d/p/lib/hbci/current
hb=$PWD/bin/linux/gcc/hbmk2
(cd "$d" && "$hb" "$n/decimal.prg" -gtstd -autohbm- -run- -o"$d/decimal")
printf '%s' '["1903967291919501696","1903967291919501697"]' >"$d/adjacent"
"$d/decimal" "$d/adjacent" | cmp - "$d/adjacent"
b=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["build"])' "$d/raw")
args=("$PWD/utils/hbtest" "$d/original-panel" core "$b" hbtest.prg 111 4)
python3 "$pkg/archive_wire.py" pack "${args[@]}" <"$d/raw" >"$d/decimal.json"
"$d/decimal" "$d/decimal.json" | python3 "$pkg/archive_wire.py" unpack "${args[@]}" |
    python3 "$pkg/product_guard.py" "${args[@]}"
