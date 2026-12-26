#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
tool="$lab/../hbci"
root=$(git -C "$lab" rev-parse --show-toplevel)
if [[ ${1:-} == historical ]]; then
    area=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
else
    area=$(mktemp -d /tmp/hbci-projects.XXXXXXXX)
fi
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
    22|23|24|24-reserved|25)
        python3 -B "$tool/tests/projects.py" "$area" "$1"
        ;;
    historical)
        old="$lab/../20-operational-tooling"
        for component in build.py compiler.patch observer.c observer.h; do
            cmp "$tool/hbci_runtime/$component" "$old/hbci_runtime/$component"
        done
        python3 -B "$old/tests/historical.py" "$area"
        ;;
    *)
        echo "Uso: $0 21|22|23|24|24-reserved|25|historical" >&2
        exit 2
        ;;
esac
