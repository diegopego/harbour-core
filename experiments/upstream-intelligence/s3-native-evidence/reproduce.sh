#!/bin/bash
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
E=experiments/upstream-intelligence
S=$E/s3-native-evidence
H=$E/hbci
base=3ce0d3c752bbb3dfa94039ce45380ab3e90794b1
umask 077
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
case ${1:-all} in
    new|all)
        bash "$H/regression.sh" check
        git diff --exit-code "$(cat "$S/PRODUCT")" -- "$H/install.py" "$H/hbci_runtime"
        git merge-base --is-ancestor "$(cat "$S/PRODUCT")" HEAD
        cmp SPIKE-MAIN.md "$S/SPEC.md"
        git show "$base:SPIKE-MAIN.md" | cmp - "$E/native-single-build/SPEC.md"
        d=$(mktemp -d /tmp/hbci-s3.XXXXXXXX)
        echo "$d"
        result=0
        if [[ ${1:-all} == all ]]; then
            bash "$S/history.sh" >"$d/prior.log" 2>&1 &
            job=$!
        fi
        unshare -Urn bash "$S/reproduce.sh" isolated "$(readlink /proc/self/ns/net)" "$d" || result=1
        if [[ -n ${job:-} ]]; then
            wait "$job" || result=1
            tail -20 "$d/prior.log"
        fi
        bash "$H/regression.sh" check
        exit "$result" ;;
    isolated) test "$(readlink /proc/self/ns/net)" != "$2"; d=$3 ;;
    *) exit 2 ;;
esac
export HOME=$d TMPDIR=$d
python3 -B "$S/census.py" | cmp - "$S/census.tsv"
python3 -B "$E/s2-integrity/drift.py" "$d" >"$d/drift.log"
python3 -B "$H/install.py" install --compiler-source . --prefix "$d/p" --reference "$d/ref"
python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
bash "$S/transition.sh" "$d"
bash "$S/original.sh" "$d"
bash "$S/reserve.sh" "$d"
bash "$S/presentation.sh" "$d" | tee "$d/presentation.jsonl"
bash "$S/oracle.sh" "$d"
python3 -B "$S/check.py" "$d" | tee "$d/real.jsonl"
python3 -B "$S/cuts.py" "$d" | tee "$d/cuts.jsonl"
python3 -B "$S/private.py" "$d"
python3 -B "$S/synthetic.py" "$d" | tee "$d/synthetic.jsonl"
bash "$S/current.sh" "$d"
python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
