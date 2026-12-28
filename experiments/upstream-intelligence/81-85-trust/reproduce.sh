#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
old=$(cd "$lab/../80a-80e-authority" && pwd)
native=$(cd "$lab/../80f-80j-native-authority" && pwd)
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
unset PYTHONOPTIMIZE
cmp "$root/SPIKE-MAIN.md" "$lab/SPEC.md"
base=7c75c4d0669c0063ebeee2d5756d9b09aa3df0c4
git -C "$root" merge-base --is-ancestor "$base" HEAD
"$lab/../verify-spec.sh" 80f-80j-native-authority
if "$lab/../verify-spec.sh" 80f-80j-native-authority "$root/SPIKE-MAIN.md" >/dev/null 2>&1; then
    exit 1
fi
git -C "$root" diff --exit-code "$base" -- src include contrib utils config \
    "$lab/../hbci/hbci_runtime" "$lab/../hbci/install.py" "$old" "$native" ":!experiments/upstream-intelligence/80a-80e-authority/freeze.json"
python3 - "$root" "$base" "$old/freeze.json" <<'PYLOCK'
import json
from pathlib import Path
import subprocess
import sys

root, revision, path = sys.argv[1:]
relative = Path(path).relative_to(root)
before = json.loads(subprocess.check_output(
    ["git", "-C", root, "show", f"{revision}:{relative}"]
))
after = json.loads(Path(path).read_text())
assert before["consumers"] == after["consumers"]
assert before["expiry"] == after["expiry"]
pin = "experiments/upstream-intelligence/historical-specs.txt"
prior = subprocess.check_output(["git", "-C", root, "show", f"{revision}:{pin}"])
assert (Path(root) / pin).read_bytes() == prior + f"{revision} 80f-80j-native-authority\n".encode()
assert all(after["files"].get(name) == digest for name, digest in before["files"].items()
           if name != "historical-specs.txt")
assert all(name.startswith("81-85-trust/") for name in after["files"].keys() - before["files"].keys())
PYLOCK
python3 "$old/inventory.py" >&2
python3 "$old/test_freeze.py" >&2
case ${1:-all} in
    check) exit ;;
    policy|all) ;;
    *) exit 2 ;;
esac
area=$(mktemp -d /tmp/hbci-13.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export TMPDIR=$area
cp -R -- "$lab/fixtures" "$area/"
install -Dm755 "$lab/trust" "$area/bin/hbci-trust"
python3 "$lab/experiment.py" "${1:-all}" "$lab" "$area" "$root"
