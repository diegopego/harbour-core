#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
up=${lab%/*}
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case ${1:-all} in
    check)
        cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
        "$up/verify-spec.sh" 81-85-trust
        python3 "$up/80a-80e-authority/inventory.py"
        python3 "$up/80a-80e-authority/test_freeze.py"
        exit ;;
    all) ;;
    *) exit 2 ;;
esac
area=$(mktemp -d /tmp/hbci-14.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
cp -R "$lab/fixtures" "$area/"
install -Dm755 "$lab/evidence" "$area/bin/hbci-types-evidence"
cd "$area"
python3 "$lab/experiment.py" "$lab" "$area" "$root"
