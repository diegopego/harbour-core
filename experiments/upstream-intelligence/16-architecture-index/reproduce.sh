#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
area=$(mktemp -d /tmp/hb-up16.XXXXXXXX)
finish() {
    local status=$?
    trap - EXIT
    if (( status != 0 )) && [[ -s "$area/before.json" ]]; then
        python3 -B "$lab/inventory.py" > "$area/failure.json" &&
            cmp "$area/before.json" "$area/failure.json" >&2 || true
    fi
    rm -rf -- "$area"
    exit "$status"
}
trap finish EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$area" TMP="$area" TEMP="$area" XDG_CACHE_HOME="$area/cache"
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
python3 -B "$lab/inventory.py" > "$area/before.json"
for round in 1 2; do
    mkdir "$area/$round"
    dir="$area/$round"
    python3 -B "$lab/index.py" "$dir/index.sqlite" import > "$dir/import.json"
    python3 -B "$lab/test_index.py" "$dir" > "$dir/suite.json"
done
python3 -B "$lab/inventory.py" > "$area/after.json"
cmp "$area/before.json" "$area/after.json"
cmp "$area/1/projection.json" "$area/2/projection.json"
if [[ -f "$lab/results/projection.json" ]]; then
    cmp "$lab/results/projection.json" "$area/1/projection.json"
fi
if [[ ${1:-} == --projection ]]; then
    cat "$area/1/projection.json"
else
    python3 -B - "$area" <<'PY'
import json
from pathlib import Path
import sys
area = Path(sys.argv[1])
rounds = [json.loads((area / str(i) / "suite.json").read_text()) for i in (1, 2)]
before = json.loads((area / "before.json").read_text())
print(json.dumps(dict(rounds=rounds, projection_identical=True, checkout_identical=True,
                      visible_files=before["visible"]["files"], ignored_files=before["ignored"]["files"]),
                 indent=2, ensure_ascii=False))
PY
fi
