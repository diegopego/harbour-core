#!/usr/bin/env bash
set -euo pipefail
t=$1
tool=$(realpath "$(dirname "$0")/../hbci")
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0 TMPDIR=$t
for test in regression runtime_link; do
    mkdir "$t/$test"
    if python3 "$tool/tests/$test.py" "$t/$test" >"$t/$test.out" 2>"$t/$test.log"; then
        echo "Revisar expectativa de classes restaurada em $test" >&2
        exit 1
    fi
done
grep -Fq 'assert cli("classes", "--unit", "src/rtl/tgetlist.prg"' "$t/regression.log"
grep -qx 'AssertionError' "$t/regression.log"
grep -q 'next_candidate_offset.*== 1' "$t/runtime_link.log"
grep -qx 'StopIteration' "$t/runtime_link.log"
