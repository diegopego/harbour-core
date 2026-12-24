#!/bin/bash
set -euo pipefail
control=$(cd "${1:?informe o diretório de controle}" && pwd)
cd "$control/native"
env -i HOME="$control/home" PATH=/usr/bin:/bin LC_ALL=C TERM=dumb gdb -nx -batch \
    -ex 'set debuginfod enabled off' -ex 'set disable-randomization off' \
    -ex 'break hb_ntxSeek' -ex 'break hb_waUnsupported_BVB' \
    -ex run -ex 'bt 3' -ex continue -ex 'bt 3' -ex continue ./seek
