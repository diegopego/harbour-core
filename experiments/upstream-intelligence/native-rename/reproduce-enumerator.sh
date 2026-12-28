#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-native-enumerator.XXXXXXXX)
echo "Artefatos de ensaio: $area" >&2
export PYTHONDONTWRITEBYTECODE=1
PYTHONPATH="$lab/../hbci/tests" python3 -B - "$lab" "$area" <<'PY'
from pathlib import Path
import sys
from replay_install import materialize

lab, area = map(Path, sys.argv[1:])
selected = area / "package"
materialize("6826173eb5f37b1d2b488783c6fcce369ea38b12", selected)
patch = selected / "hbci_runtime/compiler.patch"
body = patch.read_text()
anchor = "@@ -1956,3 +1961,3 @@\n"
assert body.count(anchor) == 1
patch.write_text(body.replace(anchor, (lab / "enumerator.hunk").read_text() + anchor))
PY
python3 -B "$area/package/install.py" install --prefix "$area/current" --compiler-source "$root" >&2
mkdir "$area/probe"
python3 -B "$lab/probe.py" "$area/probe" "$area/current" --enumerator-hook
