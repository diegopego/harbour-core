#!/bin/sh
set -eu
d=$(realpath "$1")
src=tests/ast/lint
cp src/compiler/harbour.yyc "$d/harboury.c"
cp src/compiler/harbour.yyh "$d/harboury.h"
flags="-DHB_LINT_TEST"
if [ "${2:-}" = wide ]; then flags="$flags -DHB_PP_ORIGIN_TEST"; fi
if [ "${2:-}" = plain ]; then flags=""; fi
set --
for file in src/compiler/*.c "$d/harboury.c" src/common/expropt[12].c src/pp/ppcore.c src/pp/obj/linux/gcc/pptable.c "$src/host.c" "$src/rule.c"; do
   [ "$file" != src/compiler/hbcmplib.c ] || continue
   obj="$d/$(basename "$file" .c).o"
   cc -O2 -std=gnu11 -Iinclude -I"$d" $flags -c "$file" -o "$obj"
   set -- "$@" "$obj"
done
bin/linux/gcc/hbmk2 "$src/host.prg" "$@" -gtstd -q0 -quiet -o"$d/bench"
