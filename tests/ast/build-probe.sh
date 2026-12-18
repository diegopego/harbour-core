#!/bin/sh
# From the repository root, after a Linux/GCC build.
set -eu
tmp=$1
shape=${2:-no}
target=${HB_PLATFORM:-linux}/${HB_COMPILER:-gcc}
parser=src/compiler/harbour.yyc
header=src/compiler/harbour.yyh
if [ -n "${HB_AST_PARSER_DIR:-}" ]; then
   parser="$HB_AST_PARSER_DIR/harboury.c"
   header="$HB_AST_PARSER_DIR/harboury.h"
fi
if [ "$shape" = --syntax ]; then
   python3 -B tests/ast/native_syntax.py "$tmp/harboury.c"
elif [ "$shape" = --hooks ] || [ "$shape" = --compare ]; then
   cp "$parser" "$tmp/harboury.c"
else
   python3 -B tests/ast/parser_probe.py "$tmp/harboury.c"
fi
cp "$header" "$tmp/harboury.h"
# The compiler library and the PP tables must share the test layouts.
# hbcmplib is a VM wrapper and is not part of the command line compiler.
case "$shape" in
   --compare) set -- -DHB_COMPARE_TEST ;;
   --syntax|--hooks)   set -- -DHB_COMP_BINDING_TEST -DHB_AST_HOOK_TEST ;;
   --shapes)  set -- -DHB_COMP_BINDING_TEST -DHB_SHAPE_TEST ;;
   --nominal) set -- -DHB_COMP_BINDING_TEST -DHB_NOMINAL_TEST ;;
   --pp-flow) set -- -DHB_COMP_BINDING_TEST -DHB_PP_FLOW_TEST ;;
   *)         set -- -DHB_COMP_BINDING_TEST ;;
esac
for file in src/compiler/*.c; do
   if [ "$file" != src/compiler/hbcmplib.c ]; then set -- "$@" "$file"; fi
done
${CC:-cc} -std=gnu11 -Wall -Wextra -Wno-missing-field-initializers \
   -DHB_PP_ORIGIN_TEST -Iinclude -I"$tmp" \
   src/main/harbour.c "$tmp/harboury.c" "$@" \
   src/common/expropt1.c src/common/expropt2.c src/pp/ppcore.c \
   "src/pp/obj/$target/pptable.c" -L"lib/$target" \
   -lhbnortl -lhbcommon -lm -lrt -o "$tmp/bindings"
