#!/bin/bash
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
E=experiments/upstream-intelligence
S=$E/s4-archive-evidence
T=$E/s3-native-evidence
H=$E/hbci
umask 077
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
case ${1:-all} in
    new|all)
        bash "$H/regression.sh" check
        git diff --exit-code "$(cat "$S/PRODUCT")" -- "$H/install.py" "$H/hbci_runtime"
        git merge-base --is-ancestor "$(cat "$S/PRODUCT")" HEAD
        cmp SPIKE-MAIN.md "$S/SPEC.md"
        git show 78242395c5f0ec7f0cb2bbe4654cc3c7418ae86b:SPIKE-MAIN.md | cmp - "$T/SPEC.md"
        d=$(mktemp -d /tmp/hbci-s4.XXXXXXXX)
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
python3 -B "$T/census.py" | cmp - "$T/census.tsv"
python3 -B "$E/s2-integrity/drift.py" "$d" >"$d/drift.log"
python3 -B "$H/install.py" install --compiler-source . --prefix "$d/p" --reference "$d/ref"
verify() {
    python3 -B "$H/install.py" verify --prefix "$d/p" --reference "$d/ref"
}
verify
result=0
python3 -B "$S/panel.py" "$d" >"$d/panel.jsonl" &
panel=$!
bash "$T/current.sh" "$d" >"$d/current.log" 2>&1 &
current=$!
python3 -B "$S/adversarial.py" "$d" | tee "$d/adversarial.jsonl" || result=1
python3 -B "$T/private.py" "$d" | tee "$d/private.jsonl" || result=1
python3 -B "$T/synthetic.py" "$d" | tee "$d/synthetic.jsonl" || result=1
bash "$S/presentation.sh" "$d" | tee "$d/presentation.jsonl" || result=1
python3 -B "$S/cuts.py" "$d" | tee "$d/cuts.jsonl" || result=1
wait "$panel" || result=1
wait "$current" || result=1
cat "$d/panel.jsonl"
tail -1 "$d/current.log"
verify
exit "$result"
