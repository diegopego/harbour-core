#!/bin/sh
set -eu
root=$PWD
target=${HB_PLATFORM:-linux}/${HB_COMPILER:-gcc}
cd "$1"
export TMPDIR="$PWD"
"$root/bin/$target/hbmk2" "$root/tests/ast/dynamic/checkmacro.prg" \
    "$root/src/vm/hvmall.c" -cflag=-DHB_MACRO_INDEX_TEST -quiet -q0 -gtstd -ocheckmacro
