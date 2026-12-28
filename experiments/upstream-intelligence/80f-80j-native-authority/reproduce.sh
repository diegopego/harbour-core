#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
cd "$(git -C "$lab" rev-parse --show-toplevel)"
base=$(dirname "$lab")
old=$base/80a-80e-authority
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
area=$(mktemp -d /tmp/hbci-12c.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR="$area"
cmp SPIKE-MAIN.md "$lab/SPEC.md"
"$base/verify-spec.sh" 80a-80e-authority
if "$base/verify-spec.sh" 80a-80e-authority SPIKE-MAIN.md >/dev/null 2>&1; then exit 1; fi
git merge-base --is-ancestor 8d92585d22999081a6802b18de97994b8ffa587b HEAD
git diff --exit-code 8d92585d22999081a6802b18de97994b8ffa587b -- "$base/hbci/hbci_runtime" "$base/hbci/install.py" "$old/rules.json"
python3 "$old/inventory.py"
python3 "$old/test_freeze.py" >&2
case ${1:-all} in
 check) exit ;;
 native|current|all) ;;
 *) exit 2 ;;
esac
if [[ ${1:-all} != native ]]; then
    for mode in check current; do
        bwrap --unshare-net --ro-bind / / --dev /dev --proc /proc --bind /tmp /tmp \
            --ro-bind "$old/SPEC.md" "$PWD/SPIKE-MAIN.md" "$old/reproduce.sh" "$mode" >"$area/$mode"
    done
    if [[ ${1:-all} == all ]]; then
        "$old/history.sh" historical >"$area/historical"
        "$old/history.sh" all >"$area/all"
        "$old/history.sh" bench | python3 "$base/71-75-refactor/matrix.py" >"$area/matrix.json"
    fi
    python3 "$lab/summary12.py" "$area" >"$area/regression.json"
fi
"$lab/build.sh" "$area/build"
python3 "$lab/static.py" "$area/build" >"$area/static.json"
python3 "$lab/run.py" "$area/build" >"$area/native.json"
bash "$lab/discovery.sh" "$area" >"$area/discovery.json"
python3 - "$area" <<'PY'
import json,sys
from pathlib import Path
print(json.dumps({f.stem:json.loads(f.read_text()) for f in Path(sys.argv[1]).glob('*.json')},ensure_ascii=False))
PY
