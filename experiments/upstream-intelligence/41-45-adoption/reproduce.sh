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

print(json.dumps({report.stem: json.loads(report.read_text(encoding="utf-8"))
                  for report in sorted(Path(sys.argv[1]).glob("*.json"))}, ensure_ascii=False, indent=2))
PY
        ;;
    runtime) python3 -B "$tool/tests/runtime_link.py" "$area" ;;
    cumulative|regression|semantics|compatibility) python3 -B "$tool/tests/$1.py" "$area" ;;
    pp) python3 -B "$tool/tests/preprocessor.py" "$area" all ;;
    pp-review) python3 -B "$tool/tests/preprocessor.py" "$area" review ;;
    contrib) python3 -B "$tool/tests/projects.py" "$area" 23 ;;
    adoption|candidate)
        python3 -B "$tool/install.py" install --prefix "$area/producer" --compiler-source "$root" >&2
        python3 -B "$tool/tests/$1.py" "$area/test" "$area/producer/bin/hbci" --require-matches
        ;;
    storage|distribution)
        baseline=5fd7ddb42c
        if [[ $1 = storage ]]; then
            baseline=f5377181e2
        fi
        python3 -B "$tool/tests/replay_install.py" "$baseline" "$area/previous-source" "$area/previous" >&2
        python3 -B "$tool/install.py" install --prefix "$area/current" --compiler-source "$root" >&2
        if [[ $1 = distribution ]]; then
            python3 -B "$tool/tests/distribution.py" "$area/test" "$area/current" "$area/previous"
        else
            python3 -B "$tool/tests/storage.py" "$area/before" "$area/previous/bin/hbci" > "$area/before.json"
            python3 -B "$tool/tests/storage.py" "$area/after" "$area/current/bin/hbci" --require-sentinels > "$area/after.json"
            python3 -B - "$area" <<'PY'
import json
from pathlib import Path
import sys

area = Path(sys.argv[1])
before, after = (json.loads((area / f"{name}.json").read_text()) for name in ("before", "after"))
assert before["projection"] == after["projection"]
print(json.dumps(dict(before=before, after=after), indent=2))
PY
        fi
        ;;
    *) printf 'Uso: %s {all|runtime|cumulative|regression|semantics|pp|pp-review|contrib|compatibility|storage|distribution|adoption|candidate}\n' "$0" >&2; exit 2 ;;
esac
