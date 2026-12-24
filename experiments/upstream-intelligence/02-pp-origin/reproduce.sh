#!/bin/bash
set -euo pipefail

lab=$(cd "$(dirname "$0")" && pwd)
checkout=$(git -C "$lab" rev-parse --show-toplevel)
cd "$checkout"
control=$(realpath -m -- "${1:?informe um diretório novo dentro do checkout}")
case "$control" in
    "$checkout"/*) ;;
    *) echo "O diretório de controle deve ficar dentro do checkout." >&2; exit 2 ;;
esac
"$lab/../01-tools/scripts/build.sh" "$control"
source=$control/source
lib=$source/lib/linux/gcc
gcc -std=c99 -Wall -Wextra -Werror -I"$source/include" "$lab/probe.c" \
    -L"$lib" -lhbpp -lhbnortl -lhbcommon -lm -lrt -o "$control/probe"
python3 "$lab/verify.py" "$control"
