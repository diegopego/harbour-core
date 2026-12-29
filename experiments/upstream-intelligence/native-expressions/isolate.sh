#!/usr/bin/env bash
# Run only after the unmodified assertions. Check the complete symmetric difference.
set -euo pipefail
base=$(realpath "$(dirname "$0")/..")
t=$1
sed -e "s|^base=.*|base=$base|" -e '/^sed .*assert first == second/,/projection.py"$/d' \
 "$base/native-rename-b/history.sh" >"$t/isolated.sh"
python3 - "$base/hbci/tests/cumulative.py" "$t/projection.py" <<'PY'
from pathlib import Path
import sys
source, destination = map(Path, sys.argv[1:])
anchor = "        assert first == second, (name, first, second)"
assert source.read_text().count(anchor) == 1
destination.write_text(source.read_text().replace(anchor, """
        added = [v for v in second["references"] if v not in first["references"]]
        removed = [v for v in first["references"] if v not in second["references"]]
        assert first == dict(second, references=sorted(removed + [v for v in second["references"] if v not in added]))
        a, b = [[v[1:5] for v in rows] for rows in (added, removed)]
        if name == "real-gc0":
            assert a == [(57,13,"AFILE","A"),(91,16,"AFILE","A"),(121,16,"AFILE","A")] and not b
        elif name == "menuto-reservado":
            assert a == [(305,13,"AMENUITEM","A"), (310,17,"AMENUITEM","A")] and b == [(310,17,"AMENUITEM","U")], (a,b)
            assert added[1][5:] == removed[0][5:]
        else:
            assert not a and not b, (name,a,b)
        print(name, a, b, file=sys.stderr)
"""))
PY
bash "$t/isolated.sh" "$t"
