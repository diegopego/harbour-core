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
    *) exit 2 ;;
esac
