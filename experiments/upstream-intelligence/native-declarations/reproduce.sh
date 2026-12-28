#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
cd "$root"
tool=$(realpath "$lab/../hbci")
history=$(realpath "$lab/../86-90-explicit-types")
area=$(mktemp -d /tmp/hbci-native-declarations.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
mkdir "$area/empty" "$area/accept" "$area/control"

cmp SPIKE-MAIN.md "$lab/SPEC.md"
python3 -B "$lab/reproduce-history.py"
python3 -B "$tool/tests/replay_install.py" 573e372b998048645ce3a433fbb1fe46ee979615 \
  "$area/prior-package" "$area/prior"
python3 -B "$tool/install.py" install --prefix "$area/current" --compiler-source "$root"
PYTHONPATH="$tool/hbci_runtime" python3 -B - "$area/suppressed" "$root" <<'PY'
import sys
from pathlib import Path
import build

build.build(Path(sys.argv[1]), Path(sys.argv[2]), suppress_declared_type=True)
PY

bwrap --ro-bind / / --dev /dev --proc /proc \
  --ro-bind "$area/prior-package/install.py" "$tool/install.py" \
  --ro-bind "$area/prior-package/hbci_runtime" "$tool/hbci_runtime" \
  --ro-bind "$area/empty" "$lab" \
  python3 -B "$(realpath "$lab/../80a-80e-authority/test_freeze.py")"

hidden=(--ro-bind "$area/empty" "$history/results" --ro-bind /dev/null "$history/annotations.json")
bwrap --ro-bind / / --dev /dev --proc /proc --bind "$area/accept" "$area/accept" \
  "${hidden[@]}" --setenv TMPDIR "$area/accept" \
  python3 -B "$lab/acceptance.py" "$area/accept" "$area/current" "$area/prior" "${1:-137650031}"
bwrap --ro-bind / / --dev /dev --proc /proc --bind "$area/control" "$area/control" \
  "${hidden[@]}" python3 -B "$lab/controls.py" \
  "$area/control" "$area/current" "$area/suppressed" "$area/accept"
