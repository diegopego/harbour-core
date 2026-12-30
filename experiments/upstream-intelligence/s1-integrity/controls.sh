#!/bin/bash
set -euo pipefail
export D=$1
R=$2
n=$(realpath experiments/upstream-intelligence/native-call-relations)
mkdir -p "$D/units/plain"
echo -e 'FUNCTION F( x )\nRETURN x + x' >"$D/units/plain/plain.prg"
c=("$D/current/bin/hbci" --project "$D/units/plain" --state-dir "$D/stateX" --profile r4)
"${c[@]}" init --replace --file plain.prg >/dev/null
"${c[@]}" index >/dev/null
sed 's/for v in c8f9aa4d b7776511/for v in X/;s|cd "$(dirname "$0")"|cd "$1/R4"|' "$R/R4/controls.sh" >"$D/faults.sh"
bash "$D/faults.sh" "$R" >"$D/faults.log"
test "$(grep -c ' plain preview' "$D/faults.log")" = 11
test "$(grep -c ' refused ' "$D/faults.log")" = 11
mkdir "$D/new"
ln -s "$D/current" "$D/new/current"
# The original mounts require a physical prefix inside the private filesystem.
sed -e "s/9c5e849a92e4bfc67f8f7aed21ec5340c7396a28/$(cat "$n/../s1-integrity/PRODUCT")/" \
    -e 's|^prefix = t / "current"|prefix = (t / "current").resolve()|' "$n/challenge.py" >"$D/new/challenge.py"
bwrap --ro-bind / / --dev /dev --proc /proc --bind "$D" "$D" --ro-bind "$D/new/challenge.py" "$n/challenge.py" \
  python3 "$n/challenge.py" "$D/new" 869332107 >"$D/new.json"
