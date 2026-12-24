#!/usr/bin/env bash
set -euo pipefail
kit=$(cd -- "$(dirname -- "$0")" && pwd)
repo=$(git -C "$kit" rev-parse --show-toplevel)
work=${1:-$(mktemp -d "${TMPDIR:-/tmp}/harbour-spike03.XXXXXX")}
mkdir -p "$work"
work=$(cd -- "$work" && pwd)
if [[ "$work" == "$repo" || "$work" == "$repo/"* ]]; then
   printf '%s\n' 'Use um diretório vazio de trabalho fora do checkout.' >&2
   exit 1
fi
printf 'Área de reprodução: %s\n' "$work"
mkdir "$work"/{tree,tools,syntax}
git -C "$repo" archive d91a5b913ce46a6aa37274e9e31f2e374cfb1f02 |
   tar -x -C "$work/tree"
(
   cd "$work/tree"
   /usr/bin/time -v env HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no \
      make -j"${JOBS:-6}" > "$work/build.log" 2>&1
   export HB_AST_PARSER_DIR="$PWD/src/compiler/obj/linux/gcc"
   sh tests/ast/build-probe.sh "$work/tools" --hooks > "$work/tools.log" 2>&1
   sh tests/ast/build-probe.sh "$work/syntax" > "$work/syntax.log" 2>&1
   bin="$PWD/bin/linux/gcc"
   cd tests/ast/hooks
   "$bin/hbmk2" routines.prg hooks.prg -gtstd -w3 -es2 "-o$work/tools/indexer" -q0 -quiet
)
"$kit/build-observer.sh" "$work"
python3 -B "$kit/test_query.py" "$work" --keep "$work/session.jsonl"
python3 -B "$kit/test_query.py" "$work" --variant C
python3 -B "$kit/replay.py" "$work"
(
   cd "$work/tree"
   bin/linux/gcc/hbtest > "$work/hbtest.log"
   rg 'Test calls (passed|failed)' "$work/hbtest.log"
)
python3 -B "$kit/measure.py" "$work" --output "$work/results.json"
printf 'export HB_SPIKE03_WORK=%q\n' "$work"
