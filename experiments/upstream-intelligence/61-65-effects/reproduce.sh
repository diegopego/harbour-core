#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
core=$(git -C "$lab" rev-parse --show-toplevel)
tool="$lab/../hbci"
area=$(mktemp -d /tmp/hbci-effects.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp "$lab/SPEC.md" "$core/SPIKE-MAIN.md"
"$lab/../verify-spec.sh" 60a-60e-architecture
cp "$lab/../60a-60e-architecture/SPEC.md" "$area/changed"
echo changed >>"$area/changed"
if "$lab/../verify-spec.sh" 60a-60e-architecture "$area/changed" >/dev/null 2>&1; then exit 1; fi

mode=${1:-effects}
case "$mode" in
    historical)
        for mode in historical native project summaries reference calls core; do
            "$lab/../60a-60e-architecture/reproduce.sh" "$mode"
        done
        ;;
    runtime) python3 "$lab/runtime.py" "$area" ;;
    effects|project|references)
        if [[ $mode != references ]]; then
            python3 "$tool/install.py" install --prefix "$area/install" --compiler-source "$core" >&2
        fi
        if [[ $mode != project ]]; then
            python3 "$tool/tests/replay_install.py" 37ca197f380ec376ba3cae009e69be593e02efa0 \
                "$area/source" "$area/reference" >&2
        fi
        if [[ $mode != effects ]]; then
            python3 "$lab/native.py" "$area/private"
        fi
        case "$mode" in
            effects)
                "$core/bin/linux/gcc/hbmk2" "$lab/../51-55-calls/client.prg" "-o$area/client" \
                    -gtcgi -quiet -q0 -w3 -es2 >&2
                python3 "$lab/test_effects.py" "$area/check" "$area/install/bin/hbci" \
                    "$area/client" "$area/reference/bin/hbci"
                ;;
            project) python3 "$lab/project_check.py" "$area/check" "$area/private/bin/hbmk2" "$area/install/bin/hbci" ;;
            references) python3 "$lab/refcheck.py" "$area/check" "$area/private/bin/hbmk2" "$area/reference/bin/hbci" ;;
        esac
        ;;
    *) exit 2 ;;
esac
