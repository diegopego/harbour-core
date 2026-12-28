#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-diagnostics.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
"$lab/../verify-spec.sh" 76-80-diagnostics
previous="$lab/../71-75-refactor"
"$lab/../verify-spec.sh" 71-75-refactor
cp "$previous/SPEC.md" "$area/tampered"
echo changed >>"$area/tampered"
if "$lab/../verify-spec.sh" 71-75-refactor "$area/tampered" >/dev/null 2>&1; then exit 1; fi
case "${1:-all}" in
    historical)
        "$previous/reproduce.sh" all
        "$previous/reproduce.sh" historical
        exit ;;
    all) tests=(classify migrate levels) ;;
    classify|migrate|levels) tests=("$1") ;;
    *) exit 2 ;;
esac
python3 "$lab/../hbci/install.py" install --prefix "$area/install" --compiler-source "$root" >&2
"$root/bin/linux/gcc/hbmk2" "$lab/../51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -q0 -w3 -es2 >&2
if [[ ${1:-all} == all ]]; then
    git -C "$root" show 912bb41468b09639ddd5e37c256c18c5c5b605fc:experiments/upstream-intelligence/51-55-calls/client.prg >"$area/legacy.prg"
    "$root/bin/linux/gcc/hbmk2" "$area/legacy.prg" "-o$area/legacy" -gtcgi -quiet -q0 -w3 -es2 >&2
    python3 "$previous/check.py" "$area/install/bin/hbci" "$area/legacy" >"$area/legacy.json"
fi
for test in "${tests[@]}"; do
    mkdir "$area/$test"
    python3 "$lab/$test.py" "$area/$test" "$area/install/bin/hbci" "$area/client" >"$area/$test.json"
done
python3 - "$area" <<'PY'
import json
from pathlib import Path
import sys
print(json.dumps({p.stem:json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("*.json"))},
                 ensure_ascii=False, indent=2))
PY
