#!/bin/bash
set -eu
D=$1
H=experiments/upstream-intelligence/hbci
for pair in b77765113f:base 174ee0ec66:legacy-base 573e372b99:prior 884e98b2:abi9 6826173eb5:abi11 d1e8151590:abi13 c8f9aa4:abi15; do
  name=${pair#*:}
  python3 "$H/tests/replay_install.py" "${pair%:*}" "$D/$name-package" "$D/$name" >"$D/$name.log" &
  jobs+=("$!")
  if [ "${#jobs[@]}" = 3 ]; then
    for job in "${jobs[@]}"; do wait "$job"; done
    jobs=()
  fi
done
for job in "${jobs[@]}"; do wait "$job"; done
