#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
lab=$(realpath "$(dirname "$0")")
base=$(dirname "$lab")
tool=$base/hbci
b=$base/native-rename-b
root=$(git -C "$lab" rev-parse --show-toplevel)
cd "$root"
t=$(mktemp -d /tmp/n2c.XXXXXXXX)
echo "Área privada $t"
old=174ee0ec66a8e10e4278a88466c7ff88eb87d801
product=99a060a95afc97b3eed2df8a36ea1791c59ae07c
git merge-base --is-ancestor "$old" "$product"
git diff --exit-code "$product" -- "$tool/install.py" "$tool/hbci_runtime"
cmp SPIKE-MAIN.md "$lab/SPEC.md"
git show eb38ad2336:SPIKE-MAIN.md | cmp - "$lab/SPEC.md"
git show "$old:SPIKE-MAIN.md" > "$t/historical.md"
cmp "$t/historical.md" "$b/SPEC.md"
echo invalid >> "$t/historical.md"
if cmp -s "$t/historical.md" "$b/SPEC.md"; then exit 1; fi

python3 "$tool/tests/replay_install.py" "$old" "$t/base-package" "$t/base" > "$t/base.json"
python3 "$tool/install.py" install --prefix "$t/current" --compiler-source "$root" > "$t/current.log"
python3 "$b/faults.py" "$t" "$product" > "$t/fault.log"
python3 "$b/acceptance.py" "$t" direct
python3 "$b/paths.py" "$t" > "$t/paths.jsonl"
for seed in 277688668631568 136107598500153 57437800438445; do
    python3 "$lab/acceptance.py" "$t" "$seed"
done
python3 "$lab/measure.py" "$t/base" "$t/state12" > "$t/before.json"
cmp "$lab/results/before.json" "$t/before.json"
python3 "$lab/measure.py" "$t/current" "$t/state13" "$t/before.json" > "$t/after.json"
python3 "$lab/profiles.py" "$t" > "$t/profiles.jsonl"
python3 "$lab/evidence.py" "$t"
if [[ ${1:-full} == preview ]]; then exit 0; fi

mkdir "$t/b12" "$t/probe" "$t/enum"
python3 "$t/base-package/install.py" install --prefix "$t/b12/current" --compiler-source "$root" > "$t/b12/current.log"
python3 "$b/faults.py" "$t/b12" 48512fbd534fa95c6be9b5f0c454f2a4a1bd6f0a > "$t/b12/fault.log"
python3 "$b/acceptance.py" "$t/b12" isolated
python3 "$b/paths.py" "$t/b12" > "$t/b12/paths.jsonl"
python3 "$b/real.py" "$t/b12" > "$t/b12/real.jsonl"
python3 "$base/native-rename/probe.py" "$t/probe" "$t/base" --enumerator-hook > "$t/probe.json"
bash "$b/rollback.sh" "$t"
python3 "$base/native-rename/probe.py" "$t/enum" "$t/current" --enumerator-hook > "$t/enum.json"
python3 "$tool/tests/replay_install.py" 573e372b998048645ce3a433fbb1fe46ee979615 \
  "$t/prior-package" "$t/prior" > "$t/prior.json"
PYTHONPATH="$tool/hbci_runtime" python3 - "$t" <<'PY'
import sys
from pathlib import Path
import build
build.build(Path(sys.argv[1])/"suppressed", Path.cwd(), suppress_declared_type=True)
PY
bash "$b/classes.sh" "$t"
bash "$lab/history.sh" "$t"
