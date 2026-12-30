#!/bin/bash
# Existing checkout only. Never execute an indexed application.
set -euo pipefail
umask 077
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
E=experiments/upstream-intelligence
h=$E/hbci
s=$E/s1-integrity
t=$E/s2-integrity
P=$(cat "$t/PRODUCT")
base=04a14ccd1e996232e26197fc27cc8dc85c6d8c05
git merge-base --is-ancestor "$base" "$P"
git merge-base --is-ancestor "$P" HEAD
git diff --exit-code "$P" -- "$h/install.py" "$h/hbci_runtime"
git show "$base:SPIKE-MAIN.md" | cmp - "$s/SPEC.md"
cmp SPIKE-MAIN.md "$t/SPEC.md"
case ${1:-all} in
  check) exec python3 "$h/authority_check.py" ;;
  all)
    python3 "$h/authority_check.py"
    exec unshare -Urn bash "$t/reproduce.sh" isolated "$(readlink /proc/self/ns/net)" ;;
  isolated) test "$(readlink /proc/self/ns/net)" != "$2" ;;
  *) exit 2 ;;
esac
D=$(mktemp -d /tmp/hbci-s2.XXXXXXXX)
echo "$D"
export HOME=$D TMPDIR=$D
python3 "$t/drift.py" "$D" >"$D/drift.log"
(source "$t/independent.sh") &
independent=$!
(source "$t/start.sh")
wait "$independent"
python3 "$t/native.py" "$D" "$P" >"$D/lifetime.log"
python3 "$t/sites.py" "$D" >"$D/sites.log"
python3 "$t/challenge.py" "$D" >"$D/challenge-s2.log"
python3 "$t/fresh.py" "$D" >"$D/fresh-s2.log"
python3 "$t/owners.py" "$D" "$D/current/bin/hbci" >"$D/owners.log"
for v in orig/current current; do
  python3 "$t/editor.py" "$D" "$v"
done >"$D/editor.log"
python3 "$t/wire.py" "$D" >"$D/wire.log"
(source "$t/legacy.sh")
python3 "$t/catalog.py" "$D" >"$D/catalog.log"
python3 "$s/results.py" "$D"
python3 "$h/install.py" verify --prefix "$D/current" --reference "$D/receipt"
python3 "$t/summary.py" "$D"
python3 "$h/authority_check.py"
