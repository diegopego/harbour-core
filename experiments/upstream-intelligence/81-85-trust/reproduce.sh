#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
old=$(cd "$lab/../80a-80e-authority" && pwd)
native=$(cd "$lab/../80f-80j-native-authority" && pwd)
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
base=7c75c4d0669c0063ebeee2d5756d9b09aa3df0c4
git -C "$root" merge-base --is-ancestor "$base" HEAD
git -C "$root" diff --exit-code "$base" -- src include contrib utils config \
    "$lab/../hbci/hbci_runtime" "$lab/../hbci/install.py" "$old" "$native" ":!experiments/upstream-intelligence/80a-80e-authority/freeze.json"
python3 "$old/inventory.py" >&2
python3 "$old/test_freeze.py" >&2
case ${1:-all} in
    check) exit ;;
    policy|all) ;;
    *) exit 2 ;;
esac
area=$(mktemp -d /tmp/hbci-13.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR=$area
cp -R -- "$lab/fixtures" "$area/"
install -Dm755 "$lab/trust" "$area/bin/hbci-trust"
python3 "$lab/experiment.py" "${1:-all}" "$lab" "$area" "$root"
