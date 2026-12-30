# Adapt only paths and the frozen product ID in historical drivers.
set -euo pipefail
s=$(realpath experiments/upstream-intelligence/s1-integrity)
R=$D/reviews/post-n4
sed "s|^product=.*|product=$P|" "$s/suite.sh" >"$D/suite.sh"
sed "s|\$(cat .*PRODUCT\")|$P|" "$s/controls.sh" >"$D/controls.sh"
sed 's|--ro-bind "$t/empty" "$base/s1-integrity"|--ro-bind "$t/empty" "$base/s2-integrity" --ro-bind "$t/empty" "$base/s1-integrity"|' "$s/history.sh" >"$D/history.sh"
python3 "$s/extra.py" "$D" >"$D/extra.log"
bash "$D/controls.sh" "$D" "$R"
python3 "$R/R2/compare.py" "$D"/{abi9,prior,abi11,legacy-base,abi13,base,abi15,current} >"$D/loop.log"
bash "$D/history.sh" "$D"
for suite in legacy calls real; do
  bash "$D/suite.sh" "$D" "$suite" >"$D/$suite.stdout" 2>"$D/$suite.stderr" &
  jobs+=("$!")
done
python3 "$s/abis.py" "$D" >"$D/abi-matrix.json"
for job in "${jobs[@]}"; do wait "$job"; done
