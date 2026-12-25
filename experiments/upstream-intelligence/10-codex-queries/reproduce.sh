#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
if (( $# > 1 )) || [[ ${1:-} != "" && ${1:-} != --record ]]; then
    echo "Uso: reproduce.sh [--record]" >&2
    exit 2
fi
area=$(mktemp -d /tmp/hb-up10.XXXXXXXX)
cleanup() {
    local status=$?
    trap - EXIT
    if (( status != 0 )) && [[ -s "$area/before" ]]; then
        if ! python3 -B "$lab/snapshot.py" > "$area/after-error" ||
           ! cmp -s "$area/before" "$area/after-error"; then
            echo "Inventário divergente após falha na reprodução." >&2
        fi
    fi
    rm -rf -- "$area"
    exit "$status"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$area" TMP="$area" TEMP="$area" XDG_CACHE_HOME="$area/cache"
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0 LC_ALL=C TZ=UTC
cd -- "$root"
python3 -B "$lab/snapshot.py" > "$area/before"
for round in a b; do
    mkdir -- "$area/$round"
    (
        cd -- "$area/$round"
        export TMPDIR="$PWD" TMP="$PWD" TEMP="$PWD" XDG_CACHE_HOME="$PWD/cache"
        python3 -B "$lab/test_hbq.py" > verification.json
        python3 -B "$lab/compare.py" "$PWD"
    )
done
python3 -B "$lab/snapshot.py" > "$area/after"
cmp "$area/before" "$area/after"
cmp SPIKE-MAIN.md "$lab/SPEC.md"
for file in verification.json comparison.json; do
    cmp "$area/a/$file" "$area/b/$file"
    if [[ ${1:-} != --record ]]; then
        cmp "$area/a/$file" "$lab/results/$file"
    fi
done
python3 -B - "$area" <<'PY'
import json
from pathlib import Path
import sys

area = Path(sys.argv[1])
timings = [json.loads((area / name / "timings.json").read_bytes()) for name in ("a", "b")]
report = {
    "rounds": timings,
    "ambiente_preservado": True,
    "ignorados_conferidos": json.loads((area / "before").read_bytes())["ignored_count"],
    "deterministicos_identicos": ["verification.json", "comparison.json"],
}
(area / "timing.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
for index, round in enumerate(timings, 1):
    print(f"Rodada {index} (medianas em ms, na ordem de comparison.json)")
    for case in round["consultas_na_ordem_de_comparison"]:
        print(" | ".join(f"{label} {metrics['mediana_ns'] / 1e6:.3f}" for label, metrics in case.items()))
print("Checkout conferido. Comparações determinísticas idênticas.")
PY
if [[ ${1:-} == --record ]]; then
    cp -- "$area/a/verification.json" "$area/a/comparison.json" "$area/timing.json" "$lab/results/"
fi
