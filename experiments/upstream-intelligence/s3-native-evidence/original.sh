#!/bin/bash
# Controls independent of the installed query. Reviewed original recipes only.
set -eu
D=$1
tool=$PWD/bin/linux/gcc/hbmk2
for hbp in tests/multifnc/multifnc.hbp extras/httpsrv/uhttpd.hbp; do
    name=$(basename "$hbp" .hbp)
    out=$D/$name-ref
    mkdir "$out"
    code=0
    (cd "$(dirname "$hbp")"; env -i PATH=/bin:/usr/bin HOME="$out" TMPDIR="$out" \
       "$tool" "$PWD/$name.hbp" -run- -autohbm- -rebuild -plat=linux -comp=gcc \
       "-workdir=$out/work" "-o$out/program") >"$out/messages" 2>&1 || code=$?
    printf '%s status=%s objects=%s\n' "$name" "$code" "$(find "$out" -name '*.o'|wc -l)"
done
