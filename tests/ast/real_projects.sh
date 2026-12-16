#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d "$PWD/tests/ast/run.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
export TMPDIR="$tmp"
target=${HB_PLATFORM:-linux}/${HB_COMPILER:-gcc}
sh tests/ast/build-probe.sh "$tmp" >&2
python3 -B tests/ast/real_projects.py "$tmp" "$PWD/bin/$target"
