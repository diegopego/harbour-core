#!/bin/bash
# Additional compatibility check. Start under unshare -Urn at repository root.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
e=experiments/upstream-intelligence
d=$1
p=$2
mkdir "$d"
python3 "$e/hbci/tests/replay_install.py" f301eedfa1e9a96dac0bcee823cdf9fb0da31b04 "$d/base" "$d/current"
bash "$e/s2-integrity/sample.sh" "$d"
python3 "$e/s2-integrity/probe.py" "$d" after >"$d/original"
cmp "$d/original" "$p/after-probe"
for sample in 2-18 3-4 4-11 4-17 4-34 8-11 10-11; do
  python3 "$p/current/lib/hbci/current/guard.py" <"$d/$sample"
done
