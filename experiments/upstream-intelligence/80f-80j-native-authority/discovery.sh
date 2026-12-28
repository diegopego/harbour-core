#!/bin/bash
set -eu
lab=$(cd "$(dirname "$0")" && pwd)
area=$1
python3 -B "$lab/../hbci/install.py" install --prefix "$area/install" --compiler-source "$PWD" >&2
bin/linux/gcc/hbmk2 "$lab/../51-55-calls/client.prg" "-o$area/client" -gtcgi -quiet -q0 -w3 -es2 >&2
python3 -B "$lab/discovery.py" "$area"
