#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d "$PWD/tests/ast/run.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
export TMPDIR="$tmp"
target=${HB_PLATFORM:-linux}/${HB_COMPILER:-gcc}
${CC:-cc} -Wall -Wextra -DHB_PP_ORIGIN_TEST -Iinclude tests/ast/origins.c \
   src/pp/ppcore.c -L"lib/$target" -lhbnortl -lhbcommon -lm -lrt -o "$tmp/origins"
${CC:-cc} -Wall -Wextra -DHB_COMP_BINDING_TEST -Iinclude src/main/harbour.c \
   src/compiler/hbmain.c -L"lib/$target" -lhbcplr -lhbpp -lhbnortl -lhbcommon \
   -lm -lrt -o "$tmp/bindings"
python3 -B tests/ast/complex.py "$tmp" "$PWD/bin/$target"
python3 -B tests/ast/classes.py "$tmp" "$PWD/bin/$target"
