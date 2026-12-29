#!/usr/bin/env bash
# Use the original controls and their assertions, with the current ABI as input.
set -euo pipefail
t=$1
lab=$(realpath "$(dirname "$0")/../native-rename-b")
base=$(dirname "$lab")
tool=$base/hbci
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
sed -e "s|^lab=.*|lab=$lab|" -e 's/\\t12/\\t13/' \
    -e '/--ro-bind "\$t\/empty" "\$base\/native-rename"/a\  --ro-bind "$t/empty" "$base/native-rename-c" \\
' "$lab/n1.sh" > "$t/n1.sh"
bash "$t/n1.sh" "$t"
# The manifest tampering above must finish before other consumers start.
(
mkdir "$t/provenance_queries" "$t/pp" "$t/review"
for suite in storage provenance_queries adoption; do
  python3 "$tool/tests/$suite.py" "$t/$suite" "$t/current/bin/hbci" > "$t/$suite.json"
done
python3 "$tool/tests/distribution.py" "$t/distribution" "$t/current" "$t/base" > "$t/distribution.json"
python3 "$tool/tests/preprocessor.py" "$t/pp" all > "$t/pp-all.json"
python3 "$tool/tests/preprocessor.py" "$t/review" review > "$t/pp-review.json"
) &
suites=$!
parity=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
if python3 "$base/80a-80e-authority/parity.py" "$t/current" "$parity" >"$t/parity.json" 2>"$t/parity.log"; then
  echo "Revisar diferença histórica esperada em ForVar" >&2
  exit 1
fi
grep -q "AssertionError: ('real-gc0'" "$t/parity.log"
bash "$lab/history.sh" "$t"
python3 - "$t/all.log" <<'PY'
import sys
from pathlib import Path
assert [s for s in Path(sys.argv[1]).read_text().splitlines() if not s.endswith(" []")] == [
    "real-gc0 [(57, 13, 'AFILE', 'A'), (91, 16, 'AFILE', 'A'), (121, 16, 'AFILE', 'A')]",
    "menuto-reservado [(305, 13, 'AMENUITEM', 'A')]"]
PY
wait "$suites"
