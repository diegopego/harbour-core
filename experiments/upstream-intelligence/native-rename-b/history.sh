#!/usr/bin/env bash
# Run originals separately first. These mounts only exercise later independent controls.
set -euo pipefail
t=$1
base=$(cd "$(dirname "$0")/.." && pwd)
tool=$base/hbci
old=$base/20-operational-tooling/tests/test_operational.py
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0 TMPDIR=$t
mkdir "$t/later-reg" "$t/later-link"
sed '/assert cli("classes", "--unit", "src\/rtl\/tgetlist.prg"/,+1d' "$old" > "$t/later.py"
sed '/^message = next(row for row in messages/,/^assert deep\["candidates_incomplete"\]/d
     /^print(json.dumps(dict(modes=/,$d' "$tool/tests/runtime_link.py" > "$t/link.py"
echo 'print(json.dumps(mutation_results))' >> "$t/link.py"
sed '/assert first == second, (name, first, second)/c\
        added = [v for v in second["references"] if v not in first["references"]]\
        assert all(v[4] == "A" for v in added), added\
        assert first == dict(second, references=[v for v in second["references"] if v not in added])\
        print(name, [(v[1], v[2], v[3], v[4]) for v in added], file=sys.stderr)' \
    "$tool/tests/cumulative.py" > "$t/projection.py"
mount=(bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind "$t" "$t")
"${mount[@]}" --ro-bind "$t/later.py" "$old" python3 -B "$tool/tests/regression.py" "$t/later-reg" > "$t/later-reg.json" 2>"$t/later-reg.log" &
reg=$!
"${mount[@]}" --ro-bind "$t/link.py" "$tool/tests/runtime_link.py" python3 -B "$tool/tests/runtime_link.py" "$t/later-link" > "$t/later-link.json" 2>"$t/later-link.log" &
link=$!
parity=$(mktemp -d /tmp/hb-up19.XXXXXXXX)
"${mount[@]}" --bind "$parity" "$parity" --ro-bind "$t/projection.py" "$tool/tests/cumulative.py" \
  python3 -B "$base/80a-80e-authority/parity.py" "$t/current" "$parity" > "$t/all.json" 2>"$t/all.log"
wait "$reg"
wait "$link"
