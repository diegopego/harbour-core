#!/bin/bash
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
E=experiments/upstream-intelligence
N=$E/native-control-flow
H=$E/hbci
S=$E/s4-archive-evidence
umask 077
unset PYTHONPATH PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
case ${1:-all} in
    all|new)
        bash "$H/regression.sh" check
        cmp SPIKE-MAIN.md "$N/SPEC.md"
        git show 895acf3cd18d1798f84ee7a2af1a6dc45fafce42:SPIKE-MAIN.md | cmp - "$S/SPEC.md"
        git merge-base --is-ancestor "$(cat "$N/PRODUCT")" HEAD
        git diff --exit-code "$(cat "$N/PRODUCT")" -- "$H/install.py" "$H/hbci_runtime"
        d=$(mktemp -d /tmp/hbci-n8.XXXXXXXX)
        echo "$d"
        status=0
        if [[ ${1:-all} == all ]]; then
            bash "$N/history.sh" >"$d/history.log" 2>&1 &
            job=$!
        fi
        unshare -Urn bash "$N/reproduce.sh" isolated "$(readlink /proc/self/ns/net)" "$d" || status=1
        if [[ -n ${job:-} ]]; then
            wait "$job" || status=1
            tail -25 "$d/history.log"
        fi
        bash "$H/regression.sh" check
        exit "$status" ;;
    isolated) test "$(readlink /proc/self/ns/net)" != "$2"; d=$3 ;;
    *) exit 2 ;;
esac
export HOME=$d TMPDIR=$d
status=0
# Exercise the original S4 isolated suite with this release, in addition to history.
bash "$S/reproduce.sh" isolated "$2" "$d" >"$d/s4.log" 2>&1 || status=1
tail -6 "$d/s4.log"
python3 -B "$N/check.py" "$d" | tee "$d/flow.jsonl" || status=1
python3 -B "$N/parity.py" "$d" | tee "$d/parity.jsonl" || status=1
bash "$N/wire.sh" "$d" | tee "$d/wire.log" || status=1
python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
exit "$status"
