#!/usr/bin/env bash
set -euo pipefail

kit=$(cd -- "$(dirname -- "$0")" && pwd)
fork=$(git -C "$kit" rev-parse --show-toplevel)
work=$(mktemp -d "${TMPDIR:-/tmp}/harbour-ast-audit.XXXXXX")
printf 'Diretório de trabalho: %s\n' "$work"

a=c3ab0b9d45ddeadb1cea90dcd2f299bc4e622d64
b=4b1fbdf964b8520ccd3a03d710512e50df682f53
c=d91a5b913ce46a6aa37274e9e31f2e374cfb1f02
upstream=${1:-https://github.com/harbour/core.git}
git clone --no-checkout --single-branch --branch master "$upstream" "$work/upstream"
git -C "$work/upstream" merge-base --is-ancestor "$a" "$b"
git -C "$fork" merge-base --is-ancestor "$a" "$c"
mkdir "$work"/{A,B,C}
git -C "$work/upstream" archive "$a" | tar -x -C "$work/A"
git -C "$work/upstream" archive "$b" | tar -x -C "$work/B"
git -C "$fork" archive "$c" | tar -x -C "$work/C"

for tree in A B C; do
   (
      cd "$work/$tree"
      /usr/bin/time -v env HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no \
         make -j"${JOBS:-6}" > "../$tree.build.log" 2>&1
      bin/linux/gcc/hbtest > "../$tree.hbtest.log" 2>&1
      grep -E 'Test calls (passed|failed)' "../$tree.hbtest.log"
   )
done

(
   cd "$work/C"
   export PATH="$PWD/bin/linux/gcc:$PATH"
   export HB_AST_PARSER_DIR="$PWD/src/compiler/obj/linux/gcc"
   for suite in check_hooks check_transactions check_session check_index_scale \
                check_disk_index check_dependencies check_recovery check_native_syntax \
                classify_reductions; do
      /usr/bin/time -f '%e s %M KiB' python3 -B "tests/ast/$suite.py" > "../$suite.log" 2>&1
   done
   unset HB_AST_PARSER_DIR
   for suite in check_hooks check_transactions classify_reductions; do
      /usr/bin/time -f '%e s %M KiB' python3 -B "tests/ast/$suite.py" > "../$suite.versioned.log" 2>&1
   done
)
python3 -B "$kit/audit.py" "$work/A" "$work/B" "$work/C" "$work/cases" "$work/cases.json"
