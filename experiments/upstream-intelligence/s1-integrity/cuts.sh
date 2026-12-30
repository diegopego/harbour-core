#!/bin/bash
set -eu
D=$1
H=experiments/upstream-intelligence/hbci
for cut in push receiver; do
  src=$D/src-$cut
  mkdir "$src"
  git archive "$2" "$H/install.py" "$H/hbci_runtime" | tar -xC "$src"
  f=$src/$H/hbci_runtime/observer.c
  sed -i "/hbci_edge( \"$cut\",/c\\         (void) 0;" "$f"
  python3 "$src/$H/install.py" install --compiler-source "$PWD" --prefix "$D/$cut" >"$D/$cut.log" &
  if [ "$cut" = push ]; then first=$!; else second=$!; fi
done
wait "$first"
wait "$second"
