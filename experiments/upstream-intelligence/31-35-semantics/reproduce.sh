#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
tool="$lab/../hbci"
area=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$area" TMP="$area" TEMP="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
case "${1:-semantics}" in
    historical) python3 -B "$lab/../20-operational-tooling/tests/historical.py" "$area" ;;
    cumulative) python3 -B "$tool/tests/cumulative.py" "$area" ;;
    operational) python3 -B "$tool/tests/regression.py" "$area" ;;
    pp|pp-review)
        suite=all
        if [[ "$1" == pp-review ]]; then suite=review; fi
        python3 -B "$tool/tests/preprocessor.py" "$area" "$suite"
        ;;
    pp-compare)
        "$lab/reproduce.sh" pp > "$area/clean-a.json"
        "$lab/reproduce.sh" pp > "$area/clean-b.json"
        python3 -B "$tool/tests/preprocessor.py" "$area" compare
        ;;
    22|23|24|24-reserved|25) python3 -B "$tool/tests/projects.py" "$area" "$1" ;;
    semantics) shift $(( $# > 0 ? 1 : 0 )); python3 -B "$tool/tests/semantics.py" "$area" "$@" ;;
    *) exit 2 ;;
esac
