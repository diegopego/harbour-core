#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
tool="$lab/../hbci"
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-projects.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$area" TMP="$area" TEMP="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
case "${1:-}" in
    21)
        python3 -B "$tool/tests/regression.py" "$area"
        ;;
    22|23|24|24-reserved)
        python3 -B "$tool/tests/projects.py" "$area" "$1"
        ;;
    *)
        echo "Uso: $0 21|22|23|24|24-reserved" >&2
        exit 2
        ;;
esac
