#!/bin/bash
set -euo pipefail
d=$1
base=3ce0d3c752bbb3dfa94039ce45380ab3e90794b1
h=experiments/upstream-intelligence/hbci
git archive "$base" "$h/install.py" "$h/hbci_runtime" | tar -xC "$d"
python3 -B "$d/$h/install.py" install --compiler-source . --prefix "$d/n7" --reference "$d/ref7"
for name in utils/hbtest tests/multifnc; do
    params=(--project "$PWD/$name" --profile core --state-dir "$d/old")
    q=("$d/n7/bin/hbci" "${params[@]}")
    "${q[@]}" init --hbp "${name##*/}.hbp" --hbmk2 "$PWD/bin/linux/gcc/hbmk2" >/dev/null
    "${q[@]}" index
    status=0
    "${q[@]}" build-product --all-units || status=$?
    test "$status" = 3
    status=0
    "$d/p/bin/hbci" "${params[@]}" status || status=$?
    test "$status" = 3
done
