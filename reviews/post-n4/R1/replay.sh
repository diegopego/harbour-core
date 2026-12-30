#!/usr/bin/env bash
# A partir da raiz do checkout com o Core construído.
set -eu
umask 077
R=$PWD
T=$R/reviews/post-n4/R1
D=$(mktemp -d /tmp/hbci-r1.XXXXXXXX)
echo "$D"
export HOME=$D TMPDIR=$D
python3 -B experiments/upstream-intelligence/hbci/install.py install \
  --compiler-source "$R" --prefix "$D/prefix" >"$D/install.log" 2>&1
cd "$D"
mkdir sal mar extra log
cp "$T"/sal/peso.{prg,ch} sal/
cp "$T"/mar/{cais,guia}.prg mar/
cli=$D/prefix/bin/hbci
run(){
   local tag=$1 code=0
   shift
   printf '%q ' "$@" >>commands
   echo >>commands
   "$@" >"log/$tag" 2>"log/$tag.err" || code=$?
   echo "$tag $code" | tee -a codes
}
run version "$cli" version
q(){ local tag=$1; shift; run "$tag" "$cli" --project "$D/$p" --state-dir "$D/state" --profile direto "$@"; }
real(){ local tag=$1; shift; run "$tag" "$cli" --project "$R" --state-dir "$D/state" --profile uma "$@"; }
p=sal
q si init --mode 0 --file peso.prg -I "$D/sal" --warnings 1
q sx index --details
p=mar
q mi init --mode 0 --file cais.prg --file guia.prg
q mx index --details
real ri init --mode 0 --file src/rtl/libname.prg
real rx index --details
for x in call expression rename; do run build$x "$R/bin/linux/gcc/hbmk2" "$D/prefix/lib/hbci/current/$x-client.prg" -gtcgi -quiet -o$x; done
client(){ local t=$1 x=$2; shift 2; run "$t" "./$x" "$cli" "$D/$p" "$D/state" direto "$@"; }
p=sal
s(){ local t=$1 x=$2; shift 2; q "$t" "$x" --at peso.prg "$@"; }
for pos in '2 17' '2 35' '3 10' '4 10' '7 23'; do s d${pos// /_} declared-type $pos; done
s refs references 3 10
s def definition 5 17
s expr expression-origin 5 17
s next call-relations 5 27
s deep call-relations 8 11
repeat(){
   s first$1 call-relations 5 11
   s ok$1 rename-preview 3 10 --to liquido
   s no$1 rename-preview 3 10 --to taxa
   client hfirst$1 call peso.prg 5 11
   client hok$1 rename peso.prg 3 10 liquido
   client hno$1 rename peso.prg 3 10 taxa
}
repeat a
p=mar
q up expression-origin --at cais.prg 2 19
q cross call-relations --at cais.prg 3 11
q formal declared-type --at guia.prg 1 16
client hup expression cais.prg 2 19
client hcross call cais.prg 3 11
real rd declared-type --at src/rtl/libname.prg 49 16
real rr references --at src/rtl/libname.prg 49 16
real rc call-relations --at src/rtl/libname.prg 62 30
p=sal
old=$(python3 -c 'import json;print(json.load(open("log/firsta"))["rows"][0]["id"])')
q ida call-relations --id "$old"
echo '#define QUOTA 17' >sal/peso.ch
repeat b
q idb call-relations --id "$old"
q upd update
repeat c
q idc call-relations --id "$old"
real prefix35 call-relations --at src/rtl/libname.prg 62 35
real merge call-relations --at src/rtl/libname.prg 62 14
sha256sum log/* commands codes sal/* mar/* >phase1.sha256

# Complemento posterior à leitura dos critérios.
cp "$T/mar/mar.hbp" mar/
cp "$T/extra/ponte.prg" extra/
p=sal
q par rename-preview --at peso.prg 7 23 --to massa
run hpar "$D/rename" "$cli" "$D/sal" "$D/state" direto peso.prg 7 23 massa
p=mar
build(){ local t=$1;shift;run "$t" "$cli" --project "$D/mar" --profile build --state-dir "$D/state" "$@"; }
build i init --hbp mar.hbp --hbmk2 "$R/bin/linux/gcc/hbmk2" --harbour-include "$R/include"
build x index --details
build g call-relations --at cais.prg 3 11
p=extra
q pi init --mode 0 --file ponte.prg
q px index
for l in 2 6; do
   q c$l call-relations --at ponte.prg "$l" 18
   run h$l "$D/call" "$cli" "$D/extra" "$D/state" direto ponte.prg "$l" 18
done
printf 'FUNCTION Guia( a, b )\n   RETURN b\n' >"$D/mar/outra.prg"
echo outra.prg >>"$D/mar/mar.hbp"
build binit init --replace --hbp mar.hbp --hbmk2 "$R/bin/linux/gcc/hbmk2" --harbour-include "$R/include"
build bu update
build bg call-relations --at cais.prg 3 11
p=sal
sed -i '5c\   RETURN Pesa( taxa ) + Pesa( saldo )' "$D/sal/peso.prg"
q su update
q sl call-relations --at peso.prg 5 11
q sr call-relations --at peso.prg 5 26
sha256sum log/* commands codes sal/* mar/* extra/* >final.sha256
