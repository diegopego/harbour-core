#!/bin/bash
set -eu
lab=$(cd "$(dirname "$0")" && pwd)
out=$(realpath -m "$1")
[[ $out == /tmp/* && ! -e $out ]] || exit 2
mkdir -p "$out"/{src/vm,src/compiler,include}
for f in src/vm/{hvmall,hvm,classes,estack,itemapi}.c include/hbstack.h src/compiler/{hbopt,genc,hbmain}.c; do
    cp "$f" "$out/$f"
done
ref=$out/core
PYTHONPATH="$lab/../hbci/hbci_runtime" python3 -B - "$ref" <<'PYTHON'
from pathlib import Path
import sys, build
build.build(Path(sys.argv[1]),Path.cwd())
PYTHON
objects=()
for o in "$ref"/reference/*.o "$ref"/{plain-*,common-*,ppcore,pptable}.o; do
    case ${o##*/} in
        hbmain.o|hbopt.o|genc.o|plain-hbmain.o|plain-hbopt.o|plain-genc.o) continue ;;
    esac
    objects+=("$o")
done
for mode in original off on; do
    flags=()
    if [[ $mode = off ]]; then
        patch --fuzz=0 -s -d "$out" -p1 <"$lab/native.patch"
    elif [[ $mode = on ]]; then
        flags=(-DHBCI_TRACE)
    fi
    cc=(gcc -O1 -I"$out/include" -Iinclude -I"$lab" "${flags[@]}")
    "${cc[@]}" -Isrc/vm -c "$out/src/vm/hvmall.c" -o "$out/$mode.o"
    "${cc[@]}" -Isrc/compiler -I"$ref" "${objects[@]}" "$out"/src/compiler/{hbopt,genc,hbmain}.c \
        -lm -lrt -o "$out/$mode"
done
# Negative producer control. Omit just the optimization, keeping its own traversal.
sed '/^static HB_OPT_FUNC( hb_p_functionshort )$/,/^}/ {
    /if( pFunc->pCode/i #if 0
    /return 2;/i #endif
}' "$out/src/compiler/hbopt.c" >"$out/mutant.c"
"${cc[@]}" -Isrc/compiler -I"$ref" "${objects[@]}" "$out/mutant.c" "$out"/src/compiler/{genc,hbmain}.c \
    -lm -lrt -o "$out/mutant"
