#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
tool="$lab/../hbci"
root=$(git -C "$lab" rev-parse --show-toplevel)
case "${1:-all}" in
    historical) area=$(mktemp -d /tmp/hb-up19.XXXXXXXX) ;;
    *) area=$(mktemp -d /tmp/hbci-pp.XXXXXXXX) ;;
esac
trap 'rm -rf -- "$area"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$area" TMP="$area" TEMP="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
case "${1:-all}" in
    regression) python3 -B "$tool/tests/regression.py" "$area" ;;
    historical) python3 -B "$lab/../20-operational-tooling/tests/historical.py" "$area" ;;
    compare)
        "$lab/reproduce.sh" all > "$area/clean-a.json"
        "$lab/reproduce.sh" all > "$area/clean-b.json"
        python3 -B "$tool/tests/preprocessor.py" "$area" compare
        ;;
    22|23|24|24-reserved|25) python3 -B "$tool/tests/projects.py" "$area" "$1" ;;
    *) python3 -B "$tool/tests/preprocessor.py" "$area" "${1:-all}" ;;
esac
