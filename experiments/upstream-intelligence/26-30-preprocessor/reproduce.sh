#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-pp.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$area" TMP="$area" TEMP="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
python3 -B "$lab/../hbci/tests/preprocessor.py" "$area" "${1:-all}"
