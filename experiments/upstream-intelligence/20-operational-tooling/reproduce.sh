#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-reproduce.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$area" TMP="$area" TEMP="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
case "${1:-}" in
    --benchmark)
        python3 -B "$lab/tests/benchmark.py" "$area"
        ;;
    --reproducibility)
        for round in first second; do
            mkdir "$area/$round"
            TMPDIR="$area/$round" python3 -B "$lab/tests/test_operational.py" "$area/$round" --full > "$area/$round.json"
        done
        python3 -B - "$area" <<'PYJSON'
import json
from pathlib import Path
import sys
area = Path(sys.argv[1])
def projection(name):
    value = json.loads((area / (name + ".json")).read_text())
    coverage = {key: {k: v for k, v in value["scale"][key].items() if k != "update_ms"}
                for key in ("m19", "rtl", "core")}
    return value["fixture_counts"], coverage, [
        (row["state"], row["observed"], row["conclusions"]) for row in value["scenarios"]]
assert projection("first") == projection("second")
print(json.dumps(dict(rounds=2, logical_projection_equal=True)))
PYJSON
        ;;
    --historical)
        old=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
        trap 'rm -rf -- "$area" "$old"' EXIT
        TMPDIR="$old" python3 -B "$lab/tests/historical.py" "$old"
        ;;
    *)
        python3 -B "$lab/tests/test_operational.py" "$area" "$@"
        ;;
esac
