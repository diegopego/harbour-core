#!/usr/bin/env bash
set -euo pipefail
t=$1
tool=$(realpath "$(dirname "$0")/../hbci")
root=$(git rev-parse --show-toplevel)
prefix=$t/base
cli=("$prefix/bin/hbci" --project "$t/probe/project" --state-dir "$t/probe/state" --profile 1)
before=$(readlink "$prefix/lib/hbci/current")
"${cli[@]}" symbols > "$t/before.json"
python3 -B "$tool/install.py" install --prefix "$prefix" --compiler-source "$root" > "$t/upgrade.json"
test "$before" != "$(readlink "$prefix/lib/hbci/current")"
"${cli[@]}" rename-preview --at probe.prg 1 20 --to Proposed > "$t/stale.json"
python3 -c 'import json,sys; a=json.load(open(sys.argv[1])); assert a["state"]=="stale" and "diff" not in a' "$t/stale.json"
python3 -B "$t/base-package/install.py" install --prefix "$prefix" --compiler-source "$root" > "$t/rollback.json"
test "$before" = "$(readlink "$prefix/lib/hbci/current")"
"${cli[@]}" symbols > "$t/after.json"
python3 - "$t" <<'PY'
import json, sys
from pathlib import Path
before, after = [json.loads((Path(sys.argv[1])/f"{key}.json").read_text()) for key in ("before","after")]
for item in (before, after):
    item.pop("query_ms")
assert before == after and after["state"] == "current"
PY
