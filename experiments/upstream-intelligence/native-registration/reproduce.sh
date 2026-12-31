#!/bin/bash
# Reuse S2 tests with the frozen N5 installer and separate state.
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
lab=experiments/upstream-intelligence/native-registration
case ${1:-all} in
  all)
    bash "$lab/../hbci/regression.sh" check
    exec unshare -Urn bash "$lab/reproduce.sh" isolated "$(readlink /proc/self/ns/net)" ;;
  isolated) test "$(readlink /proc/self/ns/net)" != "$2" ;;
  *) exit 2 ;;
esac
umask 077
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
E=experiments/upstream-intelligence
h=$E/hbci
s=$E/s1-integrity
t=$E/s2-integrity
n=$E/native-registration
P=$(cat "$n/PRODUCT")
git diff --exit-code "$P" -- "$h/install.py" "$h/hbci_runtime"
git merge-base --is-ancestor "$P" HEAD
cmp SPIKE-MAIN.md "$n/SPEC.md"
git show f301eedfa1:SPIKE-MAIN.md | cmp - "$t/SPEC.md"
D=$(mktemp -d /tmp/hbci-n5.XXXXXXXX)
echo "$D"
export HOME=$D TMPDIR=$D
python3 "$t/drift.py" "$D" >"$D/drift.log"
mkdir "$D/tools" "$D/cuts"
(
  bash "$n/tools.sh" "$D/tools" >"$D/tools.log"
) &
tools_job=$!
(
  python3 "$n/cuts.py" "$D/cuts" "$P" >"$D/cuts.log"
  python3 "$n/verify.py" "$D/cuts" "$n" >"$D/verify.log"
) &
cuts_job=$!
(source "$t/independent.sh") &
independent=$!
# Preserve the negative test for an unknown ABI. 16 is now the positive case.
sed "s/('transport',16)/('transport',17)/" "$t/probe.py" >"$D/probe.py"
sed 's|"$t/probe.py"|"$D/probe.py"|' "$t/start.sh" >"$D/start.sh"
(source "$D/start.sh")
wait "$independent"
(
  python3 "$n/parity.py" "$D/parity16" "$D/current" "$n" >"$D/parity16.log"
  python3 "$n/challenge.py" "$D/challenge16" "$D/current" "$n" >"$D/challenge16.log"
  python3 "$n/link.py" "$D/challenge16/state-w3" "$D/current" >"$D/link16.log"
  python3 "$n/negative.py" "$D/decoy" "$D/current" >"$D/negative.log"
) &
challenge_job=$!
python3 "$t/native.py" "$D" "$P" >"$D/lifetime.log"
python3 "$t/sites.py" "$D" >"$D/sites.log"
python3 "$t/challenge.py" "$D" >"$D/challenge-s2.log"
python3 "$t/fresh.py" "$D" >"$D/fresh-s2.log"
python3 "$t/owners.py" "$D" "$D/current/bin/hbci" >"$D/owners.log"
for v in orig/current current; do
  python3 "$t/editor.py" "$D" "$v"
done >"$D/editor.log"
python3 "$t/wire.py" "$D" >"$D/wire.log"
sed 's/t15\//t16\//;s|--ro-bind "$t/empty" "$base/s1-integrity"|--ro-bind "$t/empty" "$base/native-registration" --ro-bind "$t/empty" "$base/s1-integrity"|' "$s/history.sh" >"$D/history16.sh"
sed 's|"$s/history.sh"|"$D/history16.sh"|' "$t/legacy.sh" >"$D/legacy16.sh"
(source "$D/legacy16.sh")
python3 "$t/catalog.py" "$D" >"$D/catalog.log"
python3 "$s/results.py" "$D"
python3 "$h/install.py" verify --prefix "$D/current" --reference "$D/receipt"
python3 "$t/summary.py" "$D"
python3 "$h/authority_check.py"
wait "$challenge_job"
wait "$cuts_job"
wait "$tools_job"
cat "$D"/{challenge16,link16,parity16,negative,verify}.log
