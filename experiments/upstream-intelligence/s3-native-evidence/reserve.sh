#!/bin/bash
set -eu
d=$1
root=$PWD
tool=$PWD/bin/linux/gcc/hbmk2
p=$PWD/contrib/hbformat
out=$d/reserve
mkdir "$out"
q=("$d/p/bin/hbci" --project "$p" --profile core --state-dir "$out/state")
"${q[@]}" init --hbp hbformat.hbp --native-evidence --hbmk2 "$tool" >/dev/null
"${q[@]}" index >"$out/index"
cat "$out/index"
status=0
"${q[@]}" build-product --all-units >"$out/product" 2>&1 || status=$?
echo "build-product=$status"
tail -c500 "$out/product"
code=0
(cd "$p"; env -i PATH=/usr/bin:/bin HOME="$out" TMPDIR="$out" "$tool" "$p/hbformat.hbp" \
 -run- -autohbm- -rebuild -plat=linux -comp=gcc "-workdir=$out/work" "-o$out/result") >"$out/messages" 2>&1 || code=$?
echo "hbmk2=$code"
ls "$out"
test "$status" = 3
test "$code" = 0 && test -s "$out/libresult.a"
(cd "$p"; env -i PATH=/usr/bin:/bin HOME="$out" TMPDIR="$out" HB_INSTALL_PREFIX="$root" \
 HB_INSTALL_INC="$root/include" HB_INSTALL_LIB="$root/lib/linux/gcc" HB_INSTALL_BIN="$root/bin/linux/gcc" \
 HBCI_EVENT="$out/res-event" "$d/p/lib/hbci/current/hbmk2" "$p/hbformat.hbp" -traceonly \
 -run- -autohbm- -rebuild -plat=linux -comp=gcc -workdir="$out/plan" -o"$out/library") >"$out/plan.log"
python3 -B - "$out" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
assert json.loads((p/'index').read_bytes())['summary']['eligible']==0
assert [Path(x).suffix for x in json.loads((p/'res-event1').read_bytes())[1]]==['.hbx','.prg','.prg']
PY
