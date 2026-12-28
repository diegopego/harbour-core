#!/bin/bash
set -eu
lab=$(cd "$(dirname "$0")" && pwd)
out=$1
mkdir -p "$out"/{src/vm,src/compiler,include}
for f in src/vm/{hvmall,hvm,classes,estack,itemapi}.c include/hbstack.h src/compiler/{hbopt,genc}.c; do
    cp "$f" "$out/$f"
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
    "${cc[@]}" -Isrc/compiler src/main/obj/linux/gcc/harbour.o "$out"/src/compiler/{hbopt,genc}.c \
        -Llib/linux/gcc -lhbcplr -lhbpp -lhbnortl -lhbcommon -lm -o "$out/$mode"
done
# Negative producer control. Omit just the optimization, keeping its own traversal.
sed '/^static HB_OPT_FUNC( hb_p_functionshort )$/,/^}/ {
    /if( pFunc->pCode/i #if 0
    /return 2;/i #endif
}' "$out/src/compiler/hbopt.c" >"$out/mutant.c"
"${cc[@]}" -Isrc/compiler src/main/obj/linux/gcc/harbour.o "$out/mutant.c" "$out/src/compiler/genc.c" \
    -Llib/linux/gcc -lhbcplr -lhbpp -lhbnortl -lhbcommon -lm -o "$out/mutant"
