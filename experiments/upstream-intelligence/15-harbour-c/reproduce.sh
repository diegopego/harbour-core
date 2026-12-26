#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hb-up15.XXXXXXXX)
trap 'status=$?; trap - EXIT; rm -rf -- "$area"; exit "$status"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -- "$area/cache" "$area/tmp"
export TMPDIR="$area/tmp" TMP="$area/tmp" TEMP="$area/tmp" XDG_CACHE_HOME="$area/cache"
export LC_ALL=C TZ=UTC PYTHONDONTWRITEBYTECODE=1 CCACHE_DISABLE=1 GIT_OPTIONAL_LOCKS=0
cd "$root"
python3 -B "$lab/collect15.py" "$root" "$area" "$@"
