#!/bin/bash
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
E=experiments/upstream-intelligence
L=$E/native-single-build
H=$E/hbci
old=$E/native-product-provider
umask 077
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
case ${1:-all} in
 all|prior|new)
    bash "$H/regression.sh" check
    P=$(cat "$L/PRODUCT")
    git diff --exit-code "$P" -- "$H/install.py" "$H/hbci_runtime"
    git merge-base --is-ancestor "$P" HEAD
    cmp SPIKE-MAIN.md "$L/SPEC.md"
    git show a7b86aac982651b7418cf58dd97a6413caea2c49:SPIKE-MAIN.md | cmp - "$old/SPEC.md"
    git show 1ebe3f2592262314299e23a47d98fb4572b69ceb:SPIKE-MAIN.md | cmp - "$E/native-registration/SPEC.md"
    exec unshare -Urn bash "$L/reproduce.sh" isolated "$(readlink /proc/self/ns/net)" "${1:-all}" ;;
 isolated) test "$(readlink /proc/self/ns/net)" != "$2" ;;
 *) exit 2 ;;
esac
tmp=$(mktemp -d /tmp/hbci-n7.XXXXXXXX)
echo "$tmp"
export HOME=$tmp TMPDIR=$tmp
if [[ $3 != new ]]; then
    # Keep N6 assertions, redirect only the package and historical mount.
    sed -e '/^cd /d' -e 's|^P=.*|P=$(cat experiments/upstream-intelligence/native-single-build/PRODUCT)|' \
        -e 's|native-product-provider/PRODUCT|native-single-build/PRODUCT|g' \
        -e 's|--ro-bind "$t/empty" "$base/native-product-provider"|--ro-bind "$t/empty" "$base/native-single-build" --ro-bind "$t/empty" "$base/native-product-provider"|' \
        "$old/reproduce.sh" >"$tmp/prior.sh"
    bash "$tmp/prior.sh" isolated "$2" all >"$tmp/prior.log" 2>&1 &
    campaign=$!
fi
new_cases() {
    python3 "$H/install.py" install --compiler-source . --prefix "$tmp/p" --reference "$tmp/ref"
    python3 "$H/install.py" verify --prefix "$tmp/p" --reference "$tmp/ref"
    python3 "$L/check.py" "$tmp" | tee "$tmp/single.jsonl"
    python3 "$L/formats.py" "$tmp" | tee -a "$tmp/single.jsonl"
    bash "$L/core.sh" "$tmp" | tee -a "$tmp/single.jsonl"
}
status=0
if [[ $3 != prior ]]; then
    (new_cases) &
    panel=$!
    wait "$panel" || status=1
fi
if [[ $3 != new ]]; then
    wait "$campaign" || status=1
    cat "$tmp/prior.log"
fi
bash "$H/regression.sh" check
exit "$status"
