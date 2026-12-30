set -euo pipefail
E=experiments/upstream-intelligence
s=$E/s1-integrity
h=$E/hbci
R=$D/reviews/post-n4
git archive cc9d65c54704631b1088dc7c2d7b62f67f3b445b reviews/post-n4 | tar -xC "$D"
bash "$s/prior.sh" "$D" >"$D/prior-build" 2>&1 &
pri=$!
bash "$s/build.sh" "$D" "$P"
bash "$t/sample.sh" "$D"
python3 "$t/probe.py" "$D" after >"$D/after-probe"
wait "$pri"
python3 "$s/installation.py" "$D" >"$D/installation.log"
bash "$s/review.sh" "$D" "$R" "$D/current" after "$PWD/$E/76-80-diagnostics" >"$D/guard.log"
