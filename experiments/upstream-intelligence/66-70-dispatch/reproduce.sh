#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-dispatch.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
cmp "$lab/SPEC.md" "$root/SPIKE-MAIN.md"
previous="$lab/../61-65-effects"
"$lab/../verify-spec.sh" 61-65-effects
cp "$previous/SPEC.md" "$area/changed"
echo changed >>"$area/changed"
if "$lab/../verify-spec.sh" 61-65-effects "$area/changed" >/dev/null 2>&1; then exit 1; fi
mode=${1:-all}
if [[ $mode == historical ]]; then
    for suite in references runtime project effects historical; do
        "$previous/reproduce.sh" "$suite"
    done
    exit
fi
cli="$area/install/bin/hbci"
if [[ $mode != vm ]]; then
    python3 "$lab/../hbci/install.py" install --prefix "$area/install" --compiler-source "$root" >&2
    "$root/bin/linux/gcc/hbmk2" "$lab/../51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -q0 -w3 -es2 >&2
fi
modes=("$mode")
if [[ $mode == all ]]; then modes=(identity vm hrb product impact); fi
for test in "${modes[@]}"; do
    mkdir "$area/$test"
    case "$test" in
        identity) python3 "$lab/identity.py" "$area/$test" "$cli" ;;
        vm)
            python3 "$lab/check.py" "$area/$test" | tee "$area/trace.json"
            python3 "$lab/traversal.py" "$area/trace.json" ;;
        hrb) python3 "$lab/lifecycle.py" "$area/$test" "$cli" "$area/client" ;;
        product)
            python3 "$previous/native.py" "$area/private" >&2
            python3 "$lab/product.py" "$area/$test" "$cli" "$area/client" "$area/private/bin/hbmk2" ;;
        impact) python3 "$lab/public.py" "$area/$test" "$cli" "$area/client" ;;
        *) exit 2 ;;
    esac
done
