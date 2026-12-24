#!/bin/bash
set -euo pipefail

control=$(cd "${1:?informe o diretório de controle}" && pwd)
lab=$(cd "$(dirname "$0")/.." && pwd)
bin=$control/source/bin/linux/gcc
inc=$control/source/include
mkdir "$control/native"
mkdir "$control/native/tmp"
cp "$lab"/fixtures/* "$control/native/"
cd "$control/native"

run() {
    env -i HOME="$control/home" PATH="$bin:/usr/bin:/bin" LC_ALL=C TERM=dumb TMPDIR="$control/native/tmp" timeout 30 "$@"
}
compile() {
    run "$bin/harbour" "-i$inc" -q0 -n "$@"
}
build() {
    run "$bin/hbmk2" -quiet -gtstd -trace "$@" >> hbmk2.log 2>&1
}
check() {
    local output=$1 expected=$2
    tr -d '\r' < "$output" | awk 'NF' > "$output.clean"
    diff -u <(printf '%s\n' "$expected") "$output.clean"
    cat "$output.clean"
}

run "$bin/hbtest" > hbtest.log
grep -E 'Test calls|Total:' hbtest.log
compile main.prg -p -p+ -gc3 -dLOCAL_CHOICE -olocal.c
mv main.ppo local.ppo
mv main.ppt local.ppt
compile main.prg -p -p+ -gc3 -opublic.c
compile variable.prg -gc3
compile seek.prg -p -p+ -gc3
compile main.prg -gd
compile main.prg -gh
compile profile.prg -gh
compile single.prg -p -gc3
mkdir standalone-pp
cp seek.prg standalone-pp/
(
    cd standalone-pp
    run "$bin/hbpp" seek.prg "-i$inc" "-u$inc/std.ch" -w > ../hbpp.log
)
grep -i 'dbseek' standalone-pp/seek.ppo
if compile diagnostic.prg -s -ge1 > diagnostic.log 2>&1; then
    exit 1
fi
grep -i 'error E' diagnostic.log
if compile rejected-call.prg -s -ge1 > rejected-call.log 2>&1; then
    exit 1
fi
grep -i 'error E' rejected-call.log
grep -F 'Removed()' local.ppo
grep -F 'HB_FUNC_STATIC( CHOICE )' local.c
grep -F 'HB_FUNC_EXTERN( CHOICE )' public.c
test "$(rg -o 'Number\(\)' single.ppo | wc -l)" -eq 2
test "$(rg -o 'Number\(\)' local.ppo | wc -l)" -eq 3
grep -F 'HB_FUNC_EXTERN( DBSEEK )' seek.c
grep -F shared.ch main.d
grep -i 'dbseek' seek.ppo
grep -F 'DOUBLE' local.ppt
grep -i 'Number()' local.ppo
if rg -qi 'HB_FUN_REMOVED|HB_FUNCNAME\( REMOVED \)|"REMOVED"' local.c; then
    exit 1
fi
rg -i 'REMOVED' variable.c
od -An -tx1 -N6 main.hrb

build main.prg other.prg -dLOCAL_CHOICE -olocal
build main.prg other.prg -opublic
run ./local RuntimeOld > local.out
run ./public RuntimeOld > public.out
run ./public RuntimeNew > missing.out
check local.out $'choice=static\nshared=static\npublic=public\nconstant=kept\nduplicate=6\nruntime=found'
check public.out $'choice=public\nshared=public\npublic=public\nconstant=kept\nduplicate=6\nruntime=found'
grep -x runtime=missing missing.out

mkdir renamed
sed 's/^FUNCTION RuntimeOld()/FUNCTION RuntimeNew()/' other.prg > renamed/other.prg
build main.prg renamed/other.prg -orenamed-probe
run ./renamed-probe RuntimeOld > renamed-old.out
run ./renamed-probe RuntimeNew > renamed-new.out
grep -x runtime=missing renamed-old.out
grep -x runtime=found renamed-new.out

build seek.prg -oseek
run ./seek > seek.out
check seek.out $'DBFNTX found\nDBF error 30'

build -st profile.hbp
build -mt profile.hbp
run ./prof-st > st.out
run ./prof-mt > mt.out
check st.out st
check mt.out mt

build loader.prg -oloader
run ./loader profile.hrb > hrb.out
check hrb.out st
