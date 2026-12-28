#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
area=$(mktemp -d /tmp/hbci-replay.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
base=884e98b2fa134c1094012f6ac0f50d363fd51736
lab=$PWD/experiments/upstream-intelligence
tool=$lab/hbci
PYTHONPATH="$tool/tests" python3 -B -c 'import sys,pathlib,replay_install as r; r.materialize(sys.argv[1],pathlib.Path(sys.argv[2]))' "$base" "$area"
git show "$base:experiments/upstream-intelligence/76-80-diagnostics/policy.py" >"$area/policy.py"
case ${1:-historical} in
 bench) suite=60a-60e-architecture ;;
 all|historical) suite=76-80-diagnostics ;;
 *) exit 2 ;;
esac
bwrap --ro-bind / / --dev /dev --proc /proc --bind /tmp /tmp \
  --ro-bind "$area/policy.py" "$lab/76-80-diagnostics/policy.py" \
  --ro-bind "$area/install.py" "$tool/install.py" --ro-bind "$area/hbci_runtime" "$tool/hbci_runtime" \
  "$lab/$suite/reproduce.sh" "${1:-historical}"
