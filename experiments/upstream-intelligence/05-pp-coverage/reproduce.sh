#!/usr/bin/env bash
set -euo pipefail

spike=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(git -C "$spike" rev-parse --show-toplevel)
tmp=$(mktemp -d /tmp/hb-up05.XXXXXXXX)
trap 'rc=$?; trap - EXIT; rm -rf -- "$tmp"; exit "$rc"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$tmp" TMP="$tmp" TEMP="$tmp"
export XDG_CACHE_HOME="$tmp/cache" XDG_CONFIG_HOME="$tmp/config"
export PYTHONDONTWRITEBYTECODE=1 LC_ALL=C CCACHE_DISABLE=1 GIT_OPTIONAL_LOCKS=0
unset HB_COMPILER HB_PLATFORM HB_USER_CFLAGS HB_USER_LDFLAGS HB_OPTIONS HB_PATH
unset HB_INC_INSTALL HB_LIB_INSTALL HB_BIN_INSTALL HARBOUR CLIPPER PYTHONOPTIMIZE

cd -- "$tmp"
if [[ ${1:-} == --check && $# == 1 ]]; then
    "$spike/reproduce.sh" > "$tmp/one.json"
    "$spike/reproduce.sh" > "$tmp/two.json"
    python3 "$spike/audit.py" "$tmp/one.json" "$tmp/two.json" "$spike/results"
else
    python3 "$spike/verify.py" "$root" "$tmp" "$@"
fi
