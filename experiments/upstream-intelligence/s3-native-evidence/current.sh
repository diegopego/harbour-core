#!/bin/bash
set -euo pipefail
E=experiments/upstream-intelligence
d=$1
ln -s "$d/p" "$d/current"
python3 -B "$E/s2-integrity/fresh.py" "$d" >"$d/fresh.log"
python3 -B "$E/native-registration/challenge.py" "$d/n5" "$d/p" "$E/native-registration" >"$d/n5.log"
python3 -B "$E/native-call-relations/multi.py" "$d" >"$d/n4.json"
python3 -B "$E/native-expressions/real.py" "$d/p" "$d/preview" "$E/native-expressions/results/after.json" >"$d/n3.json"
python3 -B - "$d" <<'PY'
import json, sys
from pathlib import Path
d=Path(sys.argv[1])
cases=json.loads((d/'n4.json').read_bytes())
assert [cases[k]['replayed'] for k in ('three','homonyms','one','two')]==[3,4,2,2]
rows=[r for f in json.loads((d/'n3.json').read_bytes()).values() for r in f['rows']]
assert len(rows)==41 and sum(r['edits'] for r in rows)==210
print('S3 N3 41/210, N4 3/4/2/2, N5 e fresh S2')
PY
