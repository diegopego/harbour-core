#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-refactor.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
cmp "$lab/SPEC.md" "$root/SPIKE-MAIN.md"
previous="$lab/../66-70-dispatch"
"$lab/../verify-spec.sh" 66-70-dispatch
cp "$previous/SPEC.md" "$area/tampered"
echo changed >>"$area/tampered"
if "$lab/../verify-spec.sh" 66-70-dispatch "$area/tampered" >/dev/null 2>&1; then exit 1; fi
case "${1:-all}" in
    historical)
        "$previous/reproduce.sh" all
        "$previous/reproduce.sh" historical
        exit ;;
    bench) exec_mode="$lab/../60a-60e-architecture/reproduce.sh"
        "$exec_mode" bench 3
        exit ;;
    all) ;;
    *) exit 2 ;;
esac
python3 "$lab/../hbci/install.py" install --prefix "$area/install" --compiler-source "$root" >&2
"$root/bin/linux/gcc/hbmk2" "$lab/../51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -q0 -w3 -es2 >&2
python3 "$lab/check.py" "$area/install/bin/hbci" "$area/client"
