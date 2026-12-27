#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-calls.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp "$lab/SPEC.md" "$root/SPIKE-MAIN.md"
case "${1:-calls}" in
    calls)
        python3 -B "$lab/../hbci/install.py" install --prefix "$area/installed cli" --compiler-source "$root" >&2
        "${HBMK2:-$root/bin/linux/gcc/hbmk2}" "$lab/client.prg" "-o$area/client" -gtcgi -quiet -w3 -es2 >&2
        python3 -B "$lab/test_calls.py" "$area" "$area/installed cli/bin/hbci" "$area/client" "$root"
        ;;
    runtime)
        "${HBMK2:-$root/bin/linux/gcc/hbmk2}" "$lab/fixtures/callback.prg" "-o$area/callback" -gtcgi -quiet -w3 -es2 >&2
        python3 -B "$lab/runtime_callback.py" "$area/callback"
        ;;
    core)
        python3 -B "$lab/../hbci/install.py" install --prefix "$area/install" --compiler-source "$root" >&2
        python3 -B "$lab/core_bench.py" "$area" "$area/install/bin/hbci" "$root"
        ;;
    historical) "$lab/../46-50-provenance/reproduce.sh" all ;;
    *) printf 'Uso: %s {calls|runtime|core|historical}\n' "$0" >&2; exit 2 ;;
esac
