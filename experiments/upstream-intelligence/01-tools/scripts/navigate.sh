#!/bin/bash
set -euo pipefail

control=$(cd "${1:?informe o controle}" && pwd)
clangd=$(realpath "${2:?informe o executável clangd}")
node=$(realpath "${3:?informe o executável node}")
harbour_server=$(realpath "${4:?informe server/src/main.js da extensão}")
lab=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$control/harbour-lsp"
cp "$lab"/fixtures/* "$control/harbour-lsp/"

env -i HOME="$control/home" PATH=/usr/bin:/bin LC_ALL=C \
    python3 "$lab/scripts/lsp.py" harbour "$control/harbour-lsp" "$control/harbour-lsp.log" \
    "$node" "$lab/scripts/node-ipc.js" "$harbour_server" > "$control/harbour-lsp.json"

for profile in st mt; do
    directory="$control/$profile"
    mkdir -p "$directory/cache"
    env -i HOME="$control/home" PATH=/usr/bin:/bin LC_ALL=C XDG_CACHE_HOME="$directory/cache" \
        LD_LIBRARY_PATH="${CLANGD_LIBS:-}" \
        python3 "$lab/scripts/lsp.py" c "$control/source" "$directory/clangd.log" \
        "$clangd" "--compile-commands-dir=$directory" --background-index -j=4 --limit-references=0 \
        > "$directory/clangd.json"
done
