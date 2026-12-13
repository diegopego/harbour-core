#!/bin/sh
# Run after building Harbour on Linux. Optional argument: reference compiler.
set -eu
cd "$(dirname "$0")/../.."
root=$PWD
tmp=$(mktemp -d "$root/tests/ast/run.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
export TMPDIR="$tmp"
target=${HB_PLATFORM:-linux}/${HB_COMPILER:-gcc}
compiler="$root/bin/$target/harbour"
ref=${1:-}
if [ -n "$ref" ]; then ref=$(realpath "$ref"); fi
${CC:-cc} -Wall -Wextra -Iinclude tests/ast/markers.c -L"lib/$target" \
   -lhbpp -lhbnortl -lhbcommon -lm -lrt -o "$tmp/markers"
cp tests/ast/duplo.ch tests/ast/duplo.prg "$tmp/"
cd "$tmp"
./markers
for mode in copy text; do
   set -- duplo.prg -n -q0 -p -p+ -gh
   if [ "$mode" = text ]; then set -- "$@" -dAS_TEXT; fi
   if [ -n "$ref" ]; then
      "$ref" "$@"
      for ext in ppo ppt hrb; do mv "duplo.$ext" "ref.$ext"; done
   fi
   "$compiler" "$@"
   for ext in ppo ppt hrb; do
      test -s "duplo.$ext"
      if [ -n "$ref" ]; then cmp "ref.$ext" "duplo.$ext"; fi
      rm "duplo.$ext"
   done
   echo "OK $mode"
done
