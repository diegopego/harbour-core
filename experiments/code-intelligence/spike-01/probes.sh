#!/usr/bin/env bash
set -eu
root=$(realpath "$1")
work=$(realpath -m "$2")
kit=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$work"
cd "$work"
export PATH="$root/bin/linux/gcc:$PATH"
export HB_INSTALL_PREFIX="$root"
export HB_WITHOUT_X11=yes
harbour -build > compiler.txt 2>&1
hbmk2 -version > hbmk2.txt
hbpp > hbpp.txt 2>&1 || :
harbour "$kit/plus.prg" -n -q0 -gc2 -oplus_verbose.c
harbour "$kit/plus.prg" -n -q0 -gc3 -oplus_real.c
harbour "$kit/plus.prg" -n -q0 -b -gh -oplus.hrb
hbmk2 "$kit/plus.prg" -quiet -gtstd -oplus
./plus > plus-run.txt
grep -Eq 'ADD +42 +42 +42' plus-run.txt
cp "$kit/seek.prg" .
harbour seek.prg -q0 "-i$root/include" -p+ -p -oseek.c
hbmk2 "$kit/seek.prg" -quiet -gtstd -oseek
./seek > seek-run.txt
grep -Eq 'SOFT +\.F\. +CCC' seek-run.txt
grep -Eq 'EXACT +\.T\. +AAA' seek-run.txt
for mode in plain compat; do
   mkdir -p "$mode"
   flags=()
   if [[ $mode == compat ]]; then flags=(-dHB_COMPAT_C53); fi
   ( cd "$mode"
     set +e
     cp "$kit/seek_last.prg" .
     harbour seek_last.prg -q0 -p+ -p "-i$root/include" "-u" "-u+$root/include/std.ch" "${flags[@]}" -olast.c > build.txt 2>&1
     echo "$?" > exit.txt
   )
done
gcc -I"$root/include" "$kit/layout.c" -o layout
./layout > layout.txt
hbtest > hbtest.txt
hbmk2 "$kit/cycle.prg" -quiet -gtstd -ocycle
./cycle > cycle-run.txt
grep -Eq 'ROOTED +0' cycle-run.txt
grep -Eq 'UNREACHABLE +1' cycle-run.txt
hbmk2 "$kit/item_probe.prg" "$kit/item_bridge.c" -quiet -gtstd -oitem_probe
./item_probe > item-run.txt
grep -Eq 'ARRAY_ALIAS_AND_STRING_LIFETIME +\.T\.' item-run.txt
test "$(cat plain/exit.txt)" = 1
test "$(cat compat/exit.txt)" = 0
