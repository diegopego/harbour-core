#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
previous="$lab/../41-45-adoption"
tool="$lab/../hbci"

provenance() {
    python3 -B "$tool/install.py" install --prefix "$area/install" --compiler-source "$root" >&2
    local cli="$area/install/bin/hbci"
    mkdir "$area/blocks" "$area/queries"
    python3 -B "$tool/tests/blocks.py" "$area/blocks" "$(dirname -- "$(readlink -f -- "$cli")")" > "$area/blocks.json"
    python3 -B "$tool/tests/provenance_queries.py" "$area/queries" "$cli" > "$area/queries.json"
}
case "${1:-}" in
    runtime) "$previous/reproduce.sh" runtime; exit ;;
    provenance) provenance ;;
    integrity|all)
        "$lab/../verify-spec.sh" 46-50-provenance
        while read -r revision cycle; do
            "$lab/../verify-spec.sh" "$cycle"
        done < "$lab/../historical-specs.txt"
        for cycle in 41-45-adoption 46-50-provenance; do
            cp "$lab/../$cycle/SPEC.md" "$area/altered.md"
            printf '\ncontrole negativo\n' >> "$area/altered.md"
            if "$lab/../verify-spec.sh" "$cycle" "$area/altered.md" > "$area/tamper.log" 2>&1; then
                printf 'Especificação adulterada foi aceita (%s)\n' "$cycle" >&2
                exit 1
            fi
        done
        printf '{"historical_specs":"verified","tampering":"rejected"}\n' > "$area/integrity.json"
        if [[ $1 == all ]]; then
            provenance
            for suite in all compatibility storage distribution adoption candidate; do
                "$previous/reproduce.sh" "$suite" > "$area/$suite.json"
            done
        fi
        ;;
    *) printf 'Uso: %s {integrity|runtime|provenance|all}\n' "$0" >&2; exit 2 ;;
esac

python3 -B - "$area" <<'PYJSON'
import json
from pathlib import Path
import sys

print(json.dumps({p.stem: json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("*.json"))},
                 ensure_ascii=False, indent=2))
PYJSON
