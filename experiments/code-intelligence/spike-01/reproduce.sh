#!/usr/bin/env bash
set -euo pipefail
repo=$(realpath "$1")
kit=$(cd "$(dirname "$0")" && pwd)
run=$(mktemp -d /tmp/harbour-spike01-replay.XXXXXX)
rev=7443380869dc1ca8ea62b8a075f9dd0030e5ec11
: "${INTERCEPT_BUILD:=intercept-build-18}"
: "${CLANGD:=clangd-18}"
clangd=$(command -v "$CLANGD")
mkdir "$run/source" "$run/results" "$run/cache"
export XDG_CACHE_HOME="$run/cache"
export LC_ALL=C
git -C "$repo" archive "$rev" | tar -x -C "$run/source"
git -C "$repo" ls-tree -r --name-only "$rev" > "$run/tracked"
python3 "$kit/baseline.py" "$run/source" "$run/results"
cd "$run/source"
export HB_PLATFORM=linux HB_COMPILER=gcc HB_BUILD_CONTRIBS=no
export HB_BUILD_DYN=no HB_BUILD_3RDEXT=no HB_REBUILD_PARSER=yes
fmt='wall=%e user=%U sys=%S peak_rss_kib=%M exit=%x'
/usr/bin/time -o "$run/results/build.time" -f "$fmt" \
  "$INTERCEPT_BUILD" --cdb "$run/compile-intercept.json" make -j8 > "$run/build.log" 2>&1
python3 "$kit/cdb.py" "$run/source" "$run/tracked" "$run/compile-intercept.json" \
  "$run/build.log" "$run/source/compile_commands.json" "$run/results/cdb.json"
for stage in cold warm; do
    /usr/bin/time -o "$run/results/lsp-$stage.time" -f "$fmt" \
      python3 "$kit/lsp.py" "$run/source" "$clangd" "$run/results/lsp-$stage.json"
done
bash "$kit/probes.sh" "$run/source" "$run/probes" > "$run/probes.log" 2>&1
python3 "$kit/rdd_ast.py" "$run/source" > "$run/results/rdd-ast.json"
python3 "$kit/vm_profile.py" "$run/source" > "$run/results/vm-profile.json"
python3 "$kit/hybrid.py" "$run/results" "$run/probes" > "$run/results/hybrid.jsonl"
PATH="$run/source/bin/linux/gcc:$PATH" HB_AST_PARSER_DIR="$run/source/src/compiler/obj/linux/gcc" \
  python3 -B tests/ast/check_hooks.py > "$run/hooks.log" 2>&1
printf 'Experimento em %s\n' "$run"
