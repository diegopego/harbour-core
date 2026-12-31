#!/bin/bash
# Read-only historical view, no checkout or worktree.
set -euo pipefail
base=3ce0d3c752bbb3dfa94039ce45380ab3e90794b1
E=experiments/upstream-intelligence
t=$(mktemp -d /tmp/hbci-history.XXXXXXXX)
echo "$t"
mkdir -p "$t/git/objects" "$t/git/refs" "$t/git/info"

printf '%s\n' "$base" > "$t/git/HEAD"
GIT_INDEX_FILE="$t/git/index" git read-tree "$base"
git archive "$base" AGENTS.md PLANO-HBCI-2.md SPIKE-MAIN.md "$E/hbci" | tar -xC "$t"
mkdir "$t/empty"
args=()
for p in AGENTS.md PLANO-HBCI-2.md SPIKE-MAIN.md "$E/hbci"; do
    args+=(--ro-bind "$t/$p" "$PWD/$p")
done
export GIT_OPTIONAL_LOCKS=0
ulimit -Sn 4096
exec bwrap --ro-bind / / --dev /dev --proc /proc --bind /tmp /tmp \
  "${args[@]}" --ro-bind "$t/empty" "$PWD/$E/s3-native-evidence" \
  --ro-bind "$t/git" "$PWD/.git" --ro-bind "$PWD/.git/objects" "$PWD/.git/objects" \
  --ro-bind "$PWD/.git/info" "$PWD/.git/info" \
  bash -ec 'bash experiments/upstream-intelligence/hbci/regression.sh check
            bash experiments/upstream-intelligence/hbci/regression.sh all'
