#!/usr/bin/env bash
set -euo pipefail

lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
inventory="$lab/../16-architecture-index/inventory.py"
parent=$(mktemp -d /tmp/hb19-repro.XXXXXXXX)
areas=()
finish() {
    local status=$?
    trap - EXIT
    if (( status != 0 )) && [[ -s "$parent/before.json" ]]; then
        python3 -B "$inventory" > "$parent/after.json" &&
            cmp "$parent/before.json" "$parent/after.json" >&2 || true
    fi
    for area in "${areas[@]}"; do
        rm -rf -- "$area"
    done
    rm -rf -- "$parent"
    exit "$status"
}
trap finish EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
cd -- "$root"
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp SPIKE-MAIN.md "$lab/SPEC.md"
python3 -B "$inventory" > "$parent/before.json"
for round in 1 2; do
    area=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
    areas+=("$area")
    TMPDIR="$area" TMP="$area" TEMP="$area" XDG_CACHE_HOME="$area/cache"         python3 -B "$lab/test_project.py" "$area"
done
python3 -B "$inventory" > "$parent/after.json"
cmp "$parent/before.json" "$parent/after.json"
cmp "${areas[0]}/projection.json" "${areas[1]}/projection.json"

case "${1:-}" in
    --evidence)
        python3 -B - "$parent" "${areas[@]}" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys
parent, *areas = map(Path, sys.argv[1:])
inventory = json.loads((parent / "before.json").read_text())
rounds = [json.loads((area / "evidence.json").read_text()) for area in areas]
print(json.dumps(dict(checkout_identical=True, projection_identical=True,
                      inventory_files={k: inventory[k]["files"] for k in ("visible", "ignored")},
                      projection_sha256=sha256((areas[0] / "projection.json").read_bytes()).hexdigest(),
                      rounds=rounds), ensure_ascii=False, indent=2, sort_keys=True))
PY
        ;;
    '') echo 'Aceitação concluída em duas áreas limpas. Projeção e inventário idênticos.' ;;
    *) echo "Argumento desconhecido: $1" >&2; exit 2 ;;
esac
