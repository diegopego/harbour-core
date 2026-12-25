#!/usr/bin/env bash
set -euo pipefail
lab=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hb-up08.XXXXXXXX)
trap 'status=$?; trap - EXIT; rm -rf -- "$area"; exit "$status"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

export TMPDIR="$area" TMP="$area" TEMP="$area"
export XDG_CACHE_HOME="$area/cache" PYTHONDONTWRITEBYTECODE=1
export CCACHE_DISABLE=1 LC_ALL=C TZ=UTC GIT_OPTIONAL_LOCKS=0
cd -- "$area"
python3 -B "$lab/experiment.py" "$root" "$area" "$@"
