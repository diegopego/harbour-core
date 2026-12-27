#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
cmp "$lab/SPEC.md" "$root/SPIKE-MAIN.md"
case "${1:-historical}" in
    historical)
        area=$(mktemp -d /tmp/hbci-8b-history.XXXXXXXX)
        trap 'rm -rf -- "$area"' EXIT
        old="$lab/../56-60-values"
        "$lab/../verify-spec.sh" 56-60-values
        cp "$old/SPEC.md" "$area/tampered.md"
        printf '\ncontrole negativo\n' >> "$area/tampered.md"
        if "$lab/../verify-spec.sh" 56-60-values "$area/tampered.md"; then
            exit 1
        fi
        ;;
    reference)
        for mode in values runtime upgrade historical; do
            "$lab/../56-60-values/reproduce.sh" "$mode"
        done
        ;;
    native|project|summaries)
        area=$(mktemp -d /tmp/hbci-8b-native.XXXXXXXX)
        trap 'rm -rf -- "$area"' EXIT
        export TMPDIR="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
        python3 -B "$lab/build_native.py" "$area/build" "$root"
        case "$1" in
            native)
                python3 -B "$lab/test_native.py" "$area/check" "$area/build/harbour" \
                    "$area/build/baseline/reference/harbour"
                ;;
            project) python3 -B "$lab/test_project.py" "$area/check" "$area/build/hbmk2" ;;
            summaries) python3 -B "$lab/test_summaries.py" "$area/check" "$area/build/hbmk2" ;;
        esac
        ;;
    *) exit 2 ;;
esac
