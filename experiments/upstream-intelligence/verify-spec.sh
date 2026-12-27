#!/usr/bin/env bash
set -euo pipefail
base=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cycle=${1##*/}
revision=$(awk -v cycle="$cycle" '$2 == cycle { print $1 }' "$base/historical-specs.txt")
[[ $revision =~ ^[a-f0-9]{40}$ ]] || { printf 'Referência histórica ausente: %s\n' "$cycle" >&2; exit 1; }
git -C "$base" show "$revision:experiments/upstream-intelligence/$cycle/SPEC.md" |
    cmp - "${2:-$base/$cycle/SPEC.md}"
