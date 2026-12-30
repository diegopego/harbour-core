#!/bin/bash
set -eu
d=$1
product=$2
h=experiments/upstream-intelligence/hbci
s=$(dirname "$0")
git diff --exit-code "$product" -- "$h/install.py" "$h/hbci_runtime"
bash "$s/cuts.sh" "$d" "$product" &
cuts=$!
python3 "$h/install.py" install --prefix "$d/current" --compiler-source . --reference "$d/receipt" >"$d/build.log"
wait "$cuts"
