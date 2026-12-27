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
case "${1:-}" in
    all)
        for suite in runtime cumulative regression semantics pp pp-review contrib; do
            printf 'HBCI · %s\n' "$suite" >&2
            "$lab/reproduce.sh" "$suite" > "$area/$suite.json"
        done
        python3 -B - "$area" <<'PY'
import json
from pathlib import Path
import sys

area = Path(sys.argv[1])
print(json.dumps({report.stem: json.loads(report.read_text(encoding="utf-8"))
                  for report in sorted(area.glob("*.json"))}, ensure_ascii=False, indent=2))
PY
        ;;
    runtime) python3 -B "$tool/tests/runtime_link.py" "$area" ;;
    cumulative|regression|semantics) python3 -B "$tool/tests/$1.py" "$area" ;;
    pp) python3 -B "$tool/tests/preprocessor.py" "$area" all ;;
    pp-review) python3 -B "$tool/tests/preprocessor.py" "$area" review ;;
    contrib) python3 -B "$tool/tests/projects.py" "$area" 23 ;;
    *) printf 'Uso: %s {all|runtime|cumulative|regression|semantics|pp|pp-review|contrib}\n' "$0" >&2; exit 2 ;;
esac
