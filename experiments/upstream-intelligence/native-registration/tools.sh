#!/bin/bash
# Called from the repository root inside the network namespace.
set -eu
lab=$(realpath "$(dirname "$0")")
export HOME=$1 TMPDIR=$1
d=$1
for tool in gcc clang ld gdb; do "$tool" --version | head -1; done
flags=(-g -O0 -Iinclude)
gcc "${flags[@]}" -c src/vm/hvmall.c -o "$d/vm.o"
clang "${flags[@]}" -Xclang -ast-dump -Xclang -ast-dump-filter=HB_FUN___CLSADDMSG -fsyntax-only src/vm/hvmall.c >"$d/ast"
grep -c "'hb_clsAddMsg'" "$d/ast"
for build in stock debug flip; do
  extra=()
  if [[ $build != stock ]]; then extra+=("$d/vm.o"); fi
  if [[ $build == flip ]]; then extra+=(-dFLIP); fi
  bin/linux/gcc/hbmk2 "$lab/control.prg" "${extra[@]}" -gtstd -o"$d/$build" \
    -ldflag="-Wl,--trace-symbol=HB_FUN___CLSADDMSG,-Map,$d/$build.map" -trace >"$d/$build.trace" 2>&1
  grep 'of HB_FUN___CLSADDMSG' "$d/$build.trace"
  nm "$d/$build" | grep ' T HB_FUN___CLSADDMSG'
  sha256sum "$d/$build"
  expected=O
  if [[ $build == flip ]]; then expected=I; fi
  test "$("$d/$build" run)" = "$expected"
  if [[ $build == stock ]]; then continue; fi
  sed 's/OCHRE/INDIGO/g;s/Ochre/Indigo/g' "$lab/watch.gdb" >"$d/flip.gdb"
  cp "$lab/watch.gdb" "$d/debug.gdb"
  for mode in skip create run; do
    log=$d/$build.$mode
    gdb -nx -q -batch -x "$d/$build.gdb" --args "$d/$build" "$mode" >"$log" 2>&1
    grep -q 'exited normally' "$log"
    echo "$build $mode"
    grep -E 'installed (PEBBLE|MIST)|entered-' "$log" || :
    test "$(grep -c 'installed MIST' "$log")" = 0
    test "$(grep -c 'installed PEBBLE MARK' "$log")" = "$([[ $mode == skip ]] && echo 0 || echo 1)"
    if [[ $mode != skip ]]; then
      if [[ $build == flip ]]; then grep -qx "installed PEBBLE MARK INDIGO" "$log"
      else grep -qx "installed PEBBLE MARK OCHRE" "$log"; fi
    fi
    test "$(grep -c 'entered-' "$log")" = "$([[ $mode == run ]] && echo 1 || echo 0)"
  done
done
bin/linux/gcc/hbmk2 "$lab/locked.prg" "$d/vm.o" -gtstd -o"$d/locked" >"$d/locked.trace" 2>&1
test "$("$d/locked")" = D
sha256sum "$d/locked"
gdb -nx -q -batch -x "$lab/locked.gdb" --args "$d/locked" >"$d/lock.log" 2>&1
grep -q 'exited normally' "$d/lock.log"
grep -E 'BASALT|entered-' "$d/lock.log" | tee "$d/decisions"
diff -u <(printf '%s\n' 'installed BASALT HUE LIGHT' 'installed BASALT HUE DARK' 'locked BASALT Hue' 'entered-Dark') "$d/decisions"
