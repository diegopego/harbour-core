#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
t=$1
e=$(realpath "$(dirname "$0")/..")
n=$e/native-expressions
b=$e/native-rename-b
product=9c5e849a92e4bfc67f8f7aed21ec5340c7396a28
python3 "$n/remove.py" "$t" "$product" >"$t/removed.log"
python3 "$b/faults.py" "$t" "$product" >"$t/fault.log"
python3 "$n/controls.py" "$t" >"$t/mutations.json"
python3 "$n/legacy.py" "$t" checked >"$t/checked.log"
mkdir "$t/legacy"
ln -s "$t/current" "$t/legacy/current"
ln -s "$t/fault" "$t/legacy/fault"
ln -s "$t/legacy-base" "$t/legacy/base"
python3 "$e/native-rename-c/acceptance.py" "$t/legacy" 277688668631568 >"$t/c.log"
python3 "$n/fresh.py" "$t" 187478494670810 >"$t/fresh.json"
bash "$b/classes.sh" "$t"
