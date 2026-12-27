#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-values.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR="$area" PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cmp "$lab/SPEC.md" "$root/SPIKE-MAIN.md"
hbmk=${HBMK2:-$root/bin/linux/gcc/hbmk2}
case "${1:-values}" in
    values)
        python3 -B "$lab/../hbci/install.py" install --prefix "$area/install" --compiler-source "$root" >&2
        "$hbmk" "$lab/../51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -w3 -es2 >&2
        python3 -B "$lab/test_values.py" "$area" "$area/install/bin/hbci" "$root"
        ;;
    runtime)
        "$hbmk" "$lab/fixtures/main.prg" "$lab/fixtures/middle.prg" "$lab/fixtures/leaf.prg" \
           "-o$area/exact" -gtcgi -quiet -w3 -es2 >&2
        "$hbmk" "$lab/fixtures/main.prg" "$lab/fixtures/middle.prg" "$lab/fixtures/leaf.prg" \
           "$lab/fixtures/runtime-main.prg" "-o$area/checkpoints" -gtcgi -quiet -w3 -es2 \
           -main=RuntimeValues >&2
        python3 -B "$lab/runtime_values.py" "$area/exact" "$area/checkpoints"
        ;;
    upgrade)
        python3 -B "$lab/test_upgrade.py" "$area" "$root"
        ;;
    historical)
        "$lab/../verify-spec.sh" 51-55-calls
        cp "$lab/../51-55-calls/SPEC.md" "$area/tampered.md"
        printf '\ncontrole negativo\n' >> "$area/tampered.md"
        if "$lab/../verify-spec.sh" 51-55-calls "$area/tampered.md" >/dev/null 2>&1; then
            printf 'A especificação adulterada foi aceita\n' >&2
            exit 1
        fi
        "$lab/../51-55-calls/reproduce.sh" historical
        ;;
    *) printf 'Uso: %s {values|runtime|upgrade|historical}\n' "$0" >&2; exit 2 ;;
esac
