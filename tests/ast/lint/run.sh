#!/bin/sh
# Run at the checkout root after a Linux/GCC build.
set -eu
d=$(mktemp -d)
d=$(realpath "$d")
echo "Temporary builds and timings: $d"
mkdir "$d/plain" "$d/wide"
for variant in plain wide; do
   sh tests/ast/lint/build.sh "$d/$variant" "$variant"
done
sh tests/ast/lint/build.sh "$d"
python3 -B tests/ast/lint/measure.py "$d" "${1:-11}"
bin/linux/gcc/hbmk2 tests/ast/lint/strings.prg -q0 -quiet -w3 -es2 -gtstd -o"$d/strings"
"$d/strings"
