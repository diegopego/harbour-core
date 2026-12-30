#!/bin/bash
set -euo pipefail
t=$1
base=$(realpath experiments/upstream-intelligence)
lab=$base/native-rename-b
tool=$base/hbci
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
PYTHONPATH="$tool/hbci_runtime" python3 - "$t" <<'PY'
from pathlib import Path
import build,sys
build.build(Path(sys.argv[1])/"suppressed", Path.cwd(), suppress_declared_type=True)
PY
mkdir "$t/old-tool"
git -C "$tool" archive 573e372b99 . | tar -xC "$t/old-tool"
git show d1e8151590:experiments/upstream-intelligence/historical-specs.txt >"$t/specs"
for name in policy migration; do
  git show "573e372b99:experiments/upstream-intelligence/76-80-diagnostics/$name.py" >"$t/$name.py"
done
sed -e "s|^lab=.*|lab=$lab|" -e 's/\\t12/\\t15/' \
    -e 's|"$t/prior-package/install.py" "$tool/install.py"|"$t/old-tool" "$tool"|' \
    -e '/--ro-bind "\$t\/empty" "\$base\/native-rename"/a\  --ro-bind "$t/empty" "$base/native-rename-c" --ro-bind "$t/empty" "$base/native-expressions" --ro-bind "$t/empty" "$base/native-call-relations" \\\n  --ro-bind "$t/empty" "$base/s1-integrity" --ro-bind "$t/specs" "$base/historical-specs.txt" \\\n  --ro-bind "$t/policy.py" "$base/76-80-diagnostics/policy.py" --ro-bind "$t/migration.py" "$base/76-80-diagnostics/migration.py" \\
' "$lab/n1.sh" >"$t/n1.sh"
bash "$t/n1.sh" "$t"
sed -n '/^# The manifest/,/^grep -q .*real-gc0/p' "$base/native-rename-c/history.sh" >"$t/rest.sh"
source "$t/rest.sh"
wait "$suites"
# The isolated historical continuation intentionally mounts changed test inputs.
# Exercise its original driver in that view only, after verification on the real tree.
python3 "$tool/authority_check.py"
bwrap --ro-bind / / --dev /dev --proc /proc --bind /tmp /tmp \
  --ro-bind "$t/old-tool/tests/regression.py" "$tool/tests/regression.py" \
  bash "$base/native-expressions/isolate.sh" "$t"
