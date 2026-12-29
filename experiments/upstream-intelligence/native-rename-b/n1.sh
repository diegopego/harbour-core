#!/usr/bin/env bash
set -euo pipefail
t=$1
lab=$(cd "$(dirname "$0")" && pwd)
base=$(dirname "$lab")
first=$base/native-declarations
tool=$base/hbci
history=$base/86-90-explicit-types
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
mkdir "$t/accept" "$t/control" "$t/empty"
python3 "$first/reproduce-history.py" >"$t/errata.json"
python3 "$base/80a-80e-authority/test_origin.py" "$t/authority" "$t/current" >"$t/authority.json"
bwrap --ro-bind / / --dev /dev --proc /proc \
  --ro-bind "$t/prior-package/install.py" "$tool/install.py" \
  --ro-bind "$t/prior-package/hbci_runtime" "$tool/hbci_runtime" \
  --ro-bind "$t/empty" "$first" --ro-bind "$t/empty" "$lab" \
  --ro-bind "$t/empty" "$base/native-rename" \
  python3 -B "$base/80a-80e-authority/test_freeze.py" > "$t/freeze.log"
hidden=(--ro-bind "$t/empty" "$history/results" --ro-bind /dev/null "$history/annotations.json")
bwrap --ro-bind / / --dev /dev --proc /proc --bind "$t/accept" "$t/accept" \
  "${hidden[@]}" --setenv TMPDIR "$t/accept" python3 -B "$first/acceptance.py" \
  "$t/accept" "$t/current" "$t/prior" 2756331 > "$t/accept.json"
sed 's/\\t11\\t/\\t12\\t/' "$first/controls.py" > "$t/controls.py"
bwrap --ro-bind / / --dev /dev --proc /proc --bind "$t/control" "$t/control" \
  "${hidden[@]}" python3 -B "$t/controls.py" "$t/control" "$t/current" "$t/suppressed" "$t/accept" > "$t/control.json"
