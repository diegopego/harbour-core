#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
lab=$(realpath "$(dirname "$0")")
e=$(dirname "$lab")
h=$e/hbci
b=$e/native-rename-b
c=$e/native-rename-c
cd "$(git -C "$lab" rev-parse --show-toplevel)"
t=$(mktemp -d /tmp/n3.XXXXXXXX)
echo "$t"
old=d1e815159084ebfc8a78c35118704c6311ecde83
product=303b634bfa852de323ff00c35eb5fdd44e2fd711
cmp SPIKE-MAIN.md "$lab/SPEC.md"
git show 7b0e7f521d:SPIKE-MAIN.md | cmp - "$lab/SPEC.md"
git merge-base --is-ancestor "$old" "$product"
git diff --exit-code "$product" -- "$h/install.py" "$h/hbci_runtime"
bash "$e/verify-spec.sh" native-rename-c
if bash "$e/verify-spec.sh" native-rename-c SPIKE-MAIN.md >/dev/null 2>&1; then exit 1; fi
python3 "$h/tests/replay_install.py" "$old" "$t/base-package" "$t/base" >"$t/base.log"
python3 "$c/measure.py" "$t/base" "$t/state13" "$c/results/after.json" >"$t/before.json"
python3 "$h/install.py" install --prefix "$t/current" --compiler-source "$PWD" >"$t/current.log"
"$t/current/bin/hbci" --project "$PWD" --state-dir "$t/verify" --profile alert init --file src/rtl/alert.prg --mode 0 -I "$PWD/include"
"$t/current/bin/hbci" --project "$PWD" --state-dir "$t/verify" --profile alert index --details >"$t/index.json"
python3 "$lab/real.py" profiles "$t" >"$t/profiles.jsonl"
python3 "$lab/real.py" "$t/current" "$t/state14" "$t/before.json" >"$t/after.json"
python3 "$lab/audit.py" "$t" >"$t/audit.jsonl"
python3 "$lab/fresh.py" "$t" 187478494670810 >"$t/fresh.json"
python3 "$lab/complement.py" "$t" >"$t/complement.jsonl"
python3 "$lab/challenge.py" "$t" >"$t/challenge.json"
python3 "$lab/remove.py" "$t" "$product" >"$t/removed.log"
python3 "$b/faults.py" "$t" "$product" >"$t/fault.log"
python3 "$lab/controls.py" "$t" >"$t/mutations.json"
python3 "$lab/legacy.py" "$t" checked >"$t/checked.log"
mkdir "$t/legacy"
ln -s "$t/current" "$t/legacy/current"
ln -s "$t/fault" "$t/legacy/fault"
python3 "$h/tests/replay_install.py" 174ee0ec66a8e10e4278a88466c7ff88eb87d801 \
    "$t/b-package" "$t/legacy/base" >"$t/b.json"
python3 "$c/acceptance.py" "$t/legacy" 277688668631568
if [[ ${1:-full} == preview ]]; then exit 0; fi
mkdir "$t/probe"
python3 "$e/native-rename/probe.py" "$t/probe" "$t/base" --enumerator-hook >"$t/probe.json"
mkdir "$t/saved"
mv "$t/before.json" "$t/after.json" "$t/saved/"
bash "$b/rollback.sh" "$t"
mv "$t/before.json" "$t/after.json" "$t/probe/"
mv "$t/saved/"*.json "$t/"
python3 "$h/tests/replay_install.py" 573e372b998048645ce3a433fbb1fe46ee979615 \
    "$t/prior-package" "$t/prior" >"$t/prior.json"
PYTHONPATH="$h/hbci_runtime" python3 - "$t" <<'PY'
from pathlib import Path
import build, sys
build.build(Path(sys.argv[1])/"suppressed", Path.cwd(), suppress_declared_type=True)
PY
bash "$b/classes.sh" "$t"
bash "$lab/history.sh" "$t"
python3 "$lab/evidence.py" "$t" "$t/results"
