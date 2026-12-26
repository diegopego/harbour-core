#!/usr/bin/env bash
set -euo pipefail

lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
inventory="$lab/../16-architecture-index/inventory.py"
first=$(mktemp -d /tmp/hb-up18b.XXXXXXXX)
second=
finish() {
    local status=$?
    trap - EXIT
    if (( status != 0 )) && [[ -s "$first/before.json" ]]; then
        python3 -B "$inventory" > "$first/failure.json" &&
            cmp "$first/before.json" "$first/failure.json" >&2 || true
    fi
    if [[ -n "$second" ]]; then
        rm -rf -- "$second"
    fi
    rm -rf -- "$first"
    exit "$status"
}
trap finish EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
second=$(mktemp -d /tmp/hb-up18b.XXXXXXXX)

cd -- "$root"
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp SPIKE-MAIN.md "$lab/SPEC.md"
python3 -B "$inventory" > "$first/before.json"
for area in "$first" "$second"; do
    TMPDIR="$area" TMP="$area" TEMP="$area" XDG_CACHE_HOME="$area/cache" \
        python3 -B "$lab/test_local.py" "$area"
done
python3 -B "$inventory" > "$first/after.json"
cmp "$first/before.json" "$first/after.json"
cmp "$first/projection.json" "$second/projection.json"
if [[ -f "$lab/results/projection.sha256" ]]; then
    read -r expected < "$lab/results/projection.sha256"
    actual=$(sha256sum < "$first/projection.json")
    [[ ${actual%% *} == "$expected" ]]
fi
case "${1:-}" in
    --projection) cat "$first/projection.json" ;;
    --evidence)
        python3 -B - "$first" "$second" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys
first, second = map(Path, sys.argv[1:])
rounds = [json.loads((area / "evidence.json").read_text()) for area in (first, second)]
inventory = json.loads((first / "before.json").read_text())
print(json.dumps(dict(checkout_identical=True, projection_identical=True, rounds=rounds,
                      projection_sha256=sha256((first / "projection.json").read_bytes()).hexdigest(),
                      inventory_files={kind: inventory[kind]["files"] for kind in ("visible", "ignored")}),
                 ensure_ascii=False, indent=2, sort_keys=True))
PY
        ;;
    '') echo 'Aceitação passou em duas áreas limpas. Projeção e inventário idênticos.' ;;
    *) echo "Argumento desconhecido: $1" >&2; exit 2 ;;
esac
