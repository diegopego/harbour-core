#!/usr/bin/env bash
set -euo pipefail
t=$1
base=$(realpath "$(dirname "$0")/..")
lab=$base/native-rename-b
tool=$base/hbci
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
# Pin the historical filesystem, ABI and assertions in the old launchers.
git show d1e8151590:experiments/upstream-intelligence/historical-specs.txt >"$t/specs"
sed -e "s|^lab=.*|lab=$lab|" -e 's/\\t12/\\t15/' \
    -e '/--ro-bind "\$t\/empty" "\$base\/native-rename"/a\  --ro-bind "$t/empty" "$base/native-rename-c" --ro-bind "$t/empty" "$base/native-expressions" --ro-bind "$t/empty" "$base/native-call-relations" \\\n  --ro-bind "$t/specs" "$base/historical-specs.txt" \\
' "$lab/n1.sh" >"$t/n1.sh"
bash "$t/n1.sh" "$t"
# Run N2C's unmodified suites up to and including the real-gc0 failure check.
sed -n '/^# The manifest/,/^grep -q .*real-gc0/p' "$base/native-rename-c/history.sh" >"$t/rest.sh"
source "$t/rest.sh"
wait "$suites"
bash "$base/native-expressions/isolate.sh" "$t"
