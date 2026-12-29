#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
base=$(dirname "$lab")
tool=$base/hbci
root=$(git -C "$lab" rev-parse --show-toplevel)
cd "$root"
t=$(mktemp -d /tmp/n2b.XXXXXXXX)
echo "Área privada $t"
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
cmp SPIKE-MAIN.md "$lab/SPEC.md"
old=740374a9c1f1b4dddeee8478ba2a4fb1c96702f4
git show "$old:SPIKE-MAIN.md" | cmp - "$base/native-rename/SPEC.md"
git show "$old:SPIKE-MAIN.md" > "$t/historical.md"
echo invalid >> "$t/historical.md"
if cmp -s "$t/historical.md" "$base/native-rename/SPEC.md"; then exit 1; fi
git diff --exit-code 48512fbd534fa95c6be9b5f0c454f2a4a1bd6f0a -- "$tool/install.py" "$tool/hbci_runtime"
python3 "$tool/install.py" install --prefix "$t/current" --compiler-source "$root" > "$t/current.log"
python3 "$lab/faults.py" "$t" 48512fbd534fa95c6be9b5f0c454f2a4a1bd6f0a > "$t/fault.log"
python3 "$lab/acceptance.py" "$t" verified
python3 "$lab/paths.py" "$t" > "$t/paths.jsonl"
python3 "$lab/real.py" "$t" > "$t/real.jsonl"
if [[ ${1:-full} == preview ]]; then exit 0; fi

python3 "$tool/tests/replay_install.py" "$old" "$t/base-package" "$t/base" > "$t/base.json"
python3 "$tool/tests/replay_install.py" 573e372b998048645ce3a433fbb1fe46ee979615 \
  "$t/prior-package" "$t/prior" > "$t/prior.json"
mkdir "$t/probe" "$t/enum"
mkdir "$t/accept11"
python3 "$base/native-declarations/acceptance.py" "$t/accept11" "$t/base" "$t/prior" 2756331 > "$t/accept11.json"
python3 "$base/native-rename/probe.py" "$t/probe" "$t/base" > "$t/probe.json"
python3 "$base/native-rename/probe.py" "$t/enum" "$t/current" --enumerator-hook > "$t/enum.json"
bash "$lab/rollback.sh" "$t"
PYTHONPATH="$tool/hbci_runtime" python3 - "$t" <<'PY'
import sys
from pathlib import Path
import build
build.build(Path(sys.argv[1])/"suppressed", Path.cwd(), suppress_declared_type=True)
PY
bash "$lab/n1.sh" "$t"
mkdir "$t/provenance_queries" "$t/pp" "$t/review"
for suite in storage provenance_queries adoption; do
  python3 "$tool/tests/$suite.py" "$t/$suite" "$t/current/bin/hbci" > "$t/$suite.json"
done
python3 "$tool/tests/distribution.py" "$t/distribution" "$t/current" "$t/base" > "$t/distribution.json"
python3 "$tool/tests/preprocessor.py" "$t/pp" all > "$t/pp-all.json"
python3 "$tool/tests/preprocessor.py" "$t/review" review > "$t/pp-review.json"
bash "$lab/prior.sh" "$t"
bash "$lab/classes.sh" "$t"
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
