#!/usr/bin/env bash
set -euo pipefail

lab=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
tmp=$(mktemp -d /tmp/hb-up03.XXXXXXXX)
trap 'rc=$?; trap - EXIT; rm -rf -- "$tmp"; exit "$rc"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
export TMPDIR="$tmp" TMP="$tmp" TEMP="$tmp"
export XDG_CACHE_HOME="$tmp/cache" XDG_CONFIG_HOME="$tmp/config"
export PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
unset HB_COMPILER HB_PLATFORM HB_USER_CFLAGS HB_USER_LDFLAGS HB_OPTIONS HB_PATH
unset HB_INC_INSTALL HB_LIB_INSTALL HB_BIN_INSTALL HARBOUR CLIPPER || true
export CCACHE_DISABLE=1

cd -- "$tmp"
python3 "$lab/verify.py" "$root" "$tmp"
