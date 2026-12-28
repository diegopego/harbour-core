#!/usr/bin/env bash
set -euo pipefail

lab=$(cd "$(dirname "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
cd "$root"
tool="$lab/../hbci"
first="$lab/../native-declarations"
area=$(mktemp -d /tmp/hbci-native-rename.XXXXXXXX)
printf 'Artefatos de ensaio: %s\n' "$area"
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE

cmp SPIKE-MAIN.md "$lab/SPEC.md"
git show 6826173eb5f37b1d2b488783c6fcce369ea38b12:SPIKE-MAIN.md |
  cmp - "$first/SPEC.md"
mkdir "$area/empty"
# Reuse the historical tests with the archived spec as the old root spec.
# The old freeze predates this laboratory, so compare its historical view.
sed -e 's@^lab=.*@lab=$N2_FIRST@' \
    -e 's@^cmp SPIKE-MAIN.md "\$lab/SPEC.md"$@git show 6826173eb5f37b1d2b488783c6fcce369ea38b12:SPIKE-MAIN.md | cmp - "$lab/SPEC.md"@' \
    -e '/--ro-bind "\$area\/empty" "\$lab"/a\  --ro-bind "$area/empty" "$N2_LAB" \\' \
    "$first/reproduce.sh" > "$area/baseline.sh"
N2_FIRST="$first" N2_LAB="$lab" bash "$area/baseline.sh" "${1:-894702}" \
  > "$area/baseline.jsonl"
python3 -B "$tool/install.py" install --prefix "$area/current" --compiler-source "$root" \
  > "$area/install.json"
mkdir "$area/probe"
python3 -B "$lab/probe.py" "$area/probe" "$area/current" > "$area/probe.json"
for unit in src/rtl/alert.prg src/rtl/adir.prg; do
  profile=${unit##*/}
  cli=("$area/current/bin/hbci" --project "$root" --state-dir "$area/real-state" --profile "$profile")
  before=$(git hash-object "$unit")
  "${cli[@]}" init --file "$unit" -I "$root/include" > "$area/$profile.init.json"
  "${cli[@]}" index --details > "$area/$profile.index.json"
  test "$before" = "$(git hash-object "$unit")"
done

python3 -B "$tool/tests/replay_install.py" 573e372b998048645ce3a433fbb1fe46ee979615 \
  "$area/prior-package" "$area/prior" > "$area/prior.json"
python3 -B "$tool/install.py" install --prefix "$area/prior" --compiler-source "$root" \
  > "$area/upgrade.json"
python3 -B "$area/prior-package/install.py" install --prefix "$area/prior" --compiler-source "$root" \
  > "$area/rollback.json"
for test in regression runtime_link; do
  mkdir "$area/$test-10" "$area/$test-11"
  set +e
  bwrap --ro-bind / / --dev /dev --proc /proc --bind "$area" "$area" \
    --ro-bind "$area/prior-package/install.py" "$(realpath "$tool/install.py")" \
    --ro-bind "$area/prior-package/hbci_runtime" "$(realpath "$tool/hbci_runtime")" \
    --setenv TMPDIR "$area" python3 -B "$tool/tests/$test.py" "$area/$test-10" \
    > "$area/$test-10.out" 2> "$area/$test-10.log"
  old_status=$?
  TMPDIR="$area" python3 -B "$tool/tests/$test.py" "$area/$test-11" \
    > "$area/$test-11.out" 2> "$area/$test-11.log"
  current_status=$?
  set -e
  printf '%s ABI 10=%s ABI 11=%s\n' "$test" "$old_status" "$current_status"
  tail -n 5 "$area/$test-10.log"
  tail -n 5 "$area/$test-11.log"
done
