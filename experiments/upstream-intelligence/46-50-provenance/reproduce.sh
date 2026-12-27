#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
previous="$lab/../41-45-adoption"
case "${1:-}" in
    integrity|all)
        cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
        while read -r revision cycle; do
            "$lab/../verify-spec.sh" "$cycle"
        done < "$lab/../historical-specs.txt"
        cp "$previous/SPEC.md" "$area/altered.md"
        printf '\ncontrole negativo\n' >> "$area/altered.md"
        if "$lab/../verify-spec.sh" 41-45-adoption "$area/altered.md" > "$area/tamper.log" 2>&1; then
            printf 'Especificação adulterada foi aceita\n' >&2
            exit 1
        fi
        printf '{"historical_specs":"verified","tampering":"rejected"}\n' > "$area/integrity.json"
        if [[ $1 == all ]]; then
            for suite in all compatibility storage distribution adoption candidate; do
                "$previous/reproduce.sh" "$suite" > "$area/$suite.json"
            done
        fi
        python3 -B - "$area" <<'PYJSON'
import json
from pathlib import Path
import sys

print(json.dumps({p.stem: json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("*.json"))},
                 ensure_ascii=False, indent=2))
PYJSON
        ;;
    *) printf 'Uso: %s {integrity|all}\n' "$0" >&2; exit 2 ;;
esac
