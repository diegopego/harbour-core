#!/usr/bin/env bash
set -euo pipefail
kit=$(cd -- "$(dirname -- "$0")" && pwd)
work=$(cd -- "$1" && pwd)
repo=$(git -C "$kit" rev-parse --show-toplevel)
for variant in p1 observed; do
   mkdir "$work/$variant" "$work/$variant-tree"
   git -C "$repo" archive d91a5b913ce46a6aa37274e9e31f2e374cfb1f02 |
      tar -x -C "$work/$variant-tree"
   tree="$work/$variant-tree"
   mkdir -p "$tree/lib/linux"
   ln -s "$work/tree/lib/linux/gcc" "$tree/lib/linux/gcc"
   cp "$work/tree/include/hbverbld.h" "$tree/include/"
   mkdir -p "$tree/src/pp/obj/linux/gcc"
   cp "$work/tree/src/pp/obj/linux/gcc/pptable.c" "$tree/src/pp/obj/linux/gcc/"
   parser="$tree/src/compiler/obj/linux/gcc"
   mkdir -p "$parser"
   flags=()
   if [[ "$variant" == p1 ]]; then flags+=(--p1-only); fi
   python3 -B "$kit/instrument.py" "$tree" "${flags[@]}"
   (
      cd "$parser"
      bison -d -oharboury.c ../../../harbour.y
   ) > "$work/$variant.bison.log" 2>&1
   (
      cd "$tree"
      HB_AST_PARSER_DIR="$parser" sh tests/ast/build-probe.sh "$work/$variant" --hooks
   ) > "$work/$variant.build.log" 2>&1
   ln -s "$work/tools/indexer" "$work/$variant/indexer"
done
