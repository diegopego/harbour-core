#!/bin/bash
set -euo pipefail
t=$1
e=$(realpath experiments/upstream-intelligence)
n=$e/native-call-relations
x=$e/native-expressions
s=$e/s1-integrity
product=$(cat "$s/PRODUCT")
export PYTHONDONTWRITEBYTECODE=1 TMPDIR=$t HOME=$t GIT_OPTIONAL_LOCKS=0
case $2 in
legacy)
 sed -e "s|^e=.*|e=$e|" -e "s/^product=.*/product=$product/" "$n/legacy.sh" >"$t/legacy.sh"
 bash -x "$t/legacy.sh" "$t";;
calls)
 python3 "$n/baseline.py" "$t" >"$t/baseline.json"
 for script in challenge removal; do
   sed "s/9c5e849a92e4bfc67f8f7aed21ec5340c7396a28/$product/" "$n/$script.py" >"$t/$script.py"
   bwrap --ro-bind / / --dev /dev --proc /proc --bind "$t" "$t" --ro-bind "$t/$script.py" "$n/$script.py" \
      python3 "$n/$script.py" "$t" 913702461 >"$t/$script.json"
 done
 python3 "$n/multi.py" "$t" >"$t/multi.json"
 python3 "$n/rollback.py" "$t" >"$t/rollback.json";;
real)
 python3 "$x/real.py" "$t/base" "$t/state-base" "$x/results/after.json" >"$t/before.json"
 python3 "$x/real.py" "$t/current" "$t/state14" "$t/before.json" >"$t/after.json"
 python3 "$x/audit.py" "$t" >"$t/audit.jsonl"
 python3 "$n/cost.py" "$t" >"$t/cost.json";;
esac
