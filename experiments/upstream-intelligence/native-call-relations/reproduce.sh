#!/usr/bin/env bash
set -euo pipefail
umask 077
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
lab=$(realpath "$(dirname "$0")")
e=$(dirname "$lab")
h=$e/hbci
n=$e/native-expressions
cd "$(git -C "$lab" rev-parse --show-toplevel)"
t=$(mktemp -d /tmp/n4.XXXXXXXX)
echo "$t"
old=b77765113f7c5b03992778fe8b353a734fb3b2a9
product=9c5e849a92e4bfc67f8f7aed21ec5340c7396a28
cmp SPIKE-MAIN.md "$lab/SPEC.md"
git show "$old":SPIKE-MAIN.md | cmp - "$n/SPEC.md"
git show 43de8ae955:SPIKE-MAIN.md | cmp - "$lab/SPEC.md"
git diff --exit-code "$product" -- "$h/install.py" "$h/hbci_runtime"
python3 "$lab/freeze_n4.py"
python3 "$h/tests/replay_install.py" "$old" "$t/base-package" "$t/base" >"$t/base.log"
python3 "$n/real.py" "$t/base" "$t/state-base" "$n/results/after.json" >"$t/before.json"
python3 "$h/install.py" install --prefix "$t/current" --compiler-source "$PWD" >"$t/build.log"
python3 "$lab/baseline.py" "$t" >"$t/baseline.json"
python3 "$lab/challenge.py" "$t" 913702461 >"$t/blind.json"
unshare -Urn bwrap --ro-bind / / --dev /dev --proc /proc --bind "$t" "$t" \
  --setenv TMPDIR "$t" python3 -B "$lab/multi.py" "$t" >"$t/multi.json"
python3 "$lab/removal.py" "$t" >"$t/removal.json"
python3 "$n/real.py" "$t/current" "$t/state14" "$t/before.json" >"$t/after.json"
python3 "$n/audit.py" "$t" >"$t/audit.jsonl"
python3 "$lab/cost.py" "$t" >"$t/cost.json"
python3 "$lab/rollback.py" "$t" >"$t/rollback.json"
python3 "$h/tests/replay_install.py" 174ee0ec66a8e10e4278a88466c7ff88eb87d801 "$t/b-package" "$t/legacy-base"
bash "$lab/legacy.sh" "$t"
python3 "$h/tests/replay_install.py" 573e372b998048645ce3a433fbb1fe46ee979615 "$t/prior-package" "$t/prior"
PYTHONPATH="$h/hbci_runtime" python3 - "$t" <<'PY'
from pathlib import Path
import build, sys
build.build(Path(sys.argv[1])/"suppressed", Path.cwd(), suppress_declared_type=True)
PY
bash "$lab/history.sh" "$t"
python3 "$lab/evidence.py" "$t" "$t/results"
