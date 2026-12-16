#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d "$PWD/tests/ast/run.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
export TMPDIR="$tmp"
target=${HB_PLATFORM:-linux}/${HB_COMPILER:-gcc}
${CC:-cc} -Wall -Wextra -DHB_PP_ORIGIN_TEST -Iinclude tests/ast/origins.c \
   src/pp/ppcore.c -L"lib/$target" -lhbnortl -lhbcommon -lm -lrt -o "$tmp/origins"
sh tests/ast/build-probe.sh "$tmp"
python3 -B tests/ast/complex.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/classes.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/positions.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/trees.py "$tmp" "$PWD/bin/$target"
sh tests/ast/build-macro.sh "$tmp"
python3 -B tests/ast/dynamic_tests.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/policy.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/forms_test.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/boundary_test.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/functional_test.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/return_test.py "$tmp" "$PWD/bin/$target"
for backend in -gc0 -gc3; do
   "$PWD/bin/$target/hbmk2" tests/ast/collections.prg -gtstd -q0 -quiet -w3 -es2 "$backend" -o"$tmp/collections$backend"
   "$tmp/collections$backend"
done
