#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
cd "$(git -C "$lab" rev-parse --show-toplevel)"
base=$(dirname "$lab")
tool=$base/hbci
previous=$base/76-80-diagnostics
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
area=$(mktemp -d /tmp/hbci-12b.XXXXXXXX)
parity=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
trap 'rm -rf -- "$area" "$parity"' EXIT
export TMPDIR="$area"
cmp SPIKE-MAIN.md "$lab/SPEC.md"
"$base/verify-spec.sh" 76-80-diagnostics
if "$base/verify-spec.sh" 76-80-diagnostics SPIKE-MAIN.md >/dev/null 2>&1; then exit 1; fi
python3 "$lab/inventory.py"
python3 "$lab/test_freeze.py" >&2
gcc -Iinclude -ffunction-sections -fdata-sections -Wl,--gc-sections "$lab/size.c" src/compiler/hbpcode.c -o "$area/size"
"$area/size" | cmp - "$lab/results/size.txt"
case ${1:-all} in
 check) exit ;;
 all|current) ;;
 *) exit 2 ;;
esac
prefix=$area/post
cli=$prefix/bin/hbci
x=$area/run
mkdir "$x" "$x"/{core,calls,levels,migrate} "$area/results"
python3 "$tool/tests/replay_install.py" 884e98b2fa134c1094012f6ac0f50d363fd51736 "$area/before" "$area/control" >&2
python3 "$tool/install.py" install --prefix "$prefix" --compiler-source "$PWD" >&2
bin/linux/gcc/hbmk2 "$base/51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -q0 -w3 -es2 >&2
python3 "$lab/test_origin.py" "$area/origin" "$prefix" >"$area/results/origin.json"
python3 "$lab/parity.py" "$prefix" "$parity" >"$area/r18.json"
python3 "$lab/compare.py" "$area/pair" "$area/control" "$prefix" "$area/client" >"$area/pair.json"
python3 "$previous/migrate.py" "$x/migrate" "$cli" "$area/client" --authority >"$x/migrate.json"
python3 "$previous/levels.py" "$x/levels" "$cli" "$area/client" >"$x/levels.json"
python3 "$lab/discovery.py" "$x/levels/state" "$cli" "$area/client" >"$area/results/discovery.json"
python3 "$tool/tests/distribution.py" "$x/distribution" "$prefix" "$area/control" >"$x/distribution.json"
python3 "$base/51-55-calls/test_calls.py" "$x/calls" "$cli" "$area/client" "$PWD" >"$x/calls.json"
python3 "$base/51-55-calls/core_bench.py" "$x/core" "$cli" "$PWD" >"$x/core.json"
python3 "$tool/tests/adoption.py" "$x/adopt" "$cli" >"$x/adopt.json"
rtl=( "$cli" --state-dir "$x/rtl" --project "$PWD" --profile rtl )
"${rtl[@]}" init --make rtl >&2
for op in index update; do "${rtl[@]}" "$op" >"$x/rtl-$op.json"; done
python3 "$lab/cost.py" "$area/cost" "$area/control" "$prefix" >"$area/results/cost.json"
if [[ ${1:-all} == all ]]; then
    "$lab/history.sh" all >"$area/recheck"
    "$lab/history.sh" historical >"$area/hist"
    "$lab/history.sh" bench | python3 "$base/71-75-refactor/matrix.py" >"$area/results/matrix.json"
    python3 "$lab/compact.py" "$area" "$area/results"
else
    cp "$area/pair.json" "$area/r18.json" "$x"/*.json "$area/results/"
fi
python3 - "$area/results" <<'PY'
import json,sys
from pathlib import Path
print(json.dumps({p.stem:json.loads(p.read_text()) for p in Path(sys.argv[1]).glob('*.json')}))
PY
