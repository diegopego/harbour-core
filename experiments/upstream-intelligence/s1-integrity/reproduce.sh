#!/bin/bash
# From the existing checkout. No worktree, no fetch, no checkout mutation.
set -euo pipefail
umask 077
s=$(realpath "$(dirname "$0")")
e=$(dirname "$s")
h=$e/hbci
cd "$(git -C "$s" rev-parse --show-toplevel)"
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
case ${1:-all} in
 check) exec python3 "$h/authority_check.py" ;;
 all)
   python3 "$h/authority_check.py"
   exec unshare -Urn bash "$s/reproduce.sh" isolated ;;
 isolated) ;;
 *) exit 2 ;;
esac
D=$(mktemp -d /tmp/hbci-s1.XXXXXXXX)
echo "$D"
export HOME=$D TMPDIR=$D
base=c8f9aa4d727a100aa22bc17f41a1189dee4a44f6
review=cc9d65c54704631b1088dc7c2d7b62f67f3b445b
product=$(cat "$s/PRODUCT")
cmp SPIKE-MAIN.md "$s/SPEC.md"
git show "$base:SPIKE-MAIN.md" | cmp - "$e/native-call-relations/SPEC.md"
git merge-base --is-ancestor "$base" "$review"
test "$(git rev-list --count "$base..$review")" = 5
git archive "$review" reviews/post-n4 | tar -xC "$D"
r=$D/reviews/post-n4
a=experiments/upstream-intelligence/76-80-diagnostics
git archive "$base" "$a/policy.py" "$a/migration.py" | tar -xC "$D"
mkdir "$D/original"
bash "$s/prior.sh" "$D"
bash "$s/cuts.sh" "$D/original" "$base"
bash "$s/review.sh" "$D/original" "$r" "$D/abi15" before "$D/$a"
bash "$s/build.sh" "$D" "$product"
# Serialize every mutation of the active prefix.
python3 "$s/installation.py" "$D" >"$D/installation.log"
python3 "$s/drift.py" "$D"
bash "$s/review.sh" "$D" "$r" "$D/current" after "$PWD/$a" >"$D/guard.log"
bash "$s/controls.sh" "$D" "$r"
python3 "$s/extra.py" "$D" >"$D/extra.log"
python3 "$s/lifetime.py" "$D" >"$D/lifetime.log"
python3 "$r/R2/compare.py" "$D"/{abi9,prior,abi11,legacy-base,abi13,base,abi15,current} >"$D/loop.log"
bash "$s/history.sh" "$D"
for suite in legacy calls real; do bash "$s/suite.sh" "$D" "$suite"; done
python3 "$s/abis.py" "$D" >"$D/abi-matrix.json"
python3 "$h/install.py" verify --prefix "$D/current" --reference "$D/receipt"
python3 "$s/results.py" "$D"
