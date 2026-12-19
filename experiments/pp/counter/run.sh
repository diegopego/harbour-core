#!/usr/bin/env bash
# Build both compilers from the same committed source, outside the checkout.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../.."
base=867e3ca90a60c2b32b3b23442bc8d0f4853bd8b0
tmp=$(mktemp -d /tmp/harbour-counter.XXXXXXXX)
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/control" "$tmp/spike"
git archive "$base" | tar -x -C "$tmp/control"
cp -a "$tmp/control/." "$tmp/spike/"
patch -d "$tmp/spike" -p1 --fuzz=0 < "$here/counter.patch"
for tree in control spike; do
    HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no \
        make -C "$tmp/$tree" -j"${JOBS:-4}"
done
for test in counter indirect; do
    python3 -B "$here/check_$test.py" "$tmp/control/bin/linux/gcc/harbour" "$tmp/spike"
done
