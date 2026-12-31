#!/bin/bash
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
E=experiments/upstream-intelligence
L=$E/native-product-provider
H=$E/hbci
N=$E/native-registration
P=$(cat "$L/PRODUCT")
umask 077
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
case ${1:-all} in
 all|new)
    bash "$H/regression.sh" check
    git diff --exit-code "$P" -- "$H/install.py" "$H/hbci_runtime"
    git merge-base --is-ancestor "$P" HEAD
    cmp SPIKE-MAIN.md "$L/SPEC.md"
    git show 1ebe3f2592262314299e23a47d98fb4572b69ceb:SPIKE-MAIN.md | cmp - "$N/SPEC.md"
    exec unshare -Urn bash "$L/reproduce.sh" isolated "$(readlink /proc/self/ns/net)" "${1:-all}" ;;
 isolated) test "$(readlink /proc/self/ns/net)" != "$2" ;;
 *) exit 2 ;;
esac
D=$(mktemp -d /tmp/hbci-n6.XXXXXXXX)
echo "$D"
export HOME=$D TMPDIR=$D
if [[ $3 == all ]]; then
    # Keep all N5 checks. Adapt only frozen input paths and historical mount.
    sed -e '/^cd /d' -e 's|^P=.*|P=$(cat experiments/upstream-intelligence/native-product-provider/PRODUCT)|' \
        -e 's|cmp SPIKE-MAIN.md "$n/SPEC.md"|git show 1ebe3f2592:SPIKE-MAIN.md \| cmp - "$n/SPEC.md"|' \
        -e '/^D=$(mktemp/d' \
        -e 's|--ro-bind "$t/empty" "$base/native-registration"|--ro-bind "$t/empty" "$base/native-product-provider" --ro-bind "$t/empty" "$base/native-registration"|' \
        "$N/reproduce.sh" >"$D/all.sh"
    (export D; bash "$D/all.sh" isolated "$2") >"$D/campaign.log" 2>&1 &
    job=$!
fi
python3 "$H/install.py" install --compiler-source . --prefix "$D/p" --reference "$D/ref"
python3 "$H/install.py" verify --prefix "$D/p" --reference "$D/ref"
python3 "$L/check.py" "$D" | tee "$D/results.jsonl"
for script in extra dynamic twins; do
    bash "$L/$script.sh" "$D" | tee -a "$D/results.jsonl"
done
python3 "$L/bytes.py" "$D" | tee -a "$D/results.jsonl"
if [[ $3 == all ]]; then
    wait "$job" || { tail -40 "$D/campaign.log"; exit 1; }
    python3 "$N/session_controls.py" "$D"
    bash "$N/s2guard.sh" "$D/s2guard" "$D"
    cat "$D/summary/s2.txt"
fi
