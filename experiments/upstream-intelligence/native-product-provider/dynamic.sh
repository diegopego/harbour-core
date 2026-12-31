#!/bin/bash
set -eu
hb=$PWD/bin/linux/gcc/hbmk2
mkdir "$1/dynamic"
cd "$1/dynamic"
cat >main.prg <<'PRG'
FUNCTION Main()
   RETURN Coral()
PRG
printf 'main.prg\nshared.hbc\n' >app.hbp
printf 'libs=lagoon\n' >shared.hbc
echo 'void HB_FUN_CORAL(void) {}' >entry.c
gcc -shared -fPIC entry.c -o liblagoon.so
q=("$1/p/bin/hbci" --project "$PWD" --state-dir "$1/dyn-state" --profile dyn)
"${q[@]}" init --hbp app.hbp --hbmk2 "$hb" >/dev/null
"${q[@]}" index >/dev/null
"${q[@]}" build-product --unit main.prg >build.json
b=$(python3 -c 'import json;print(json.load(open("build.json"))["build"])')
"${q[@]}" product-provider --at main.prg 2 11 --build "$b" >result.json
python3 - <<'PY'
import json,subprocess
p=json.load(open("result.json"))
r,=p["rows"]
assert r["decision"]=="unknown" and r["first_missing"]=="static-link-proof"
assert not r["product_selection"]
elf=p["product"]["path"]
assert "liblagoon.so" in subprocess.check_output(["readelf","-d",elf],text=True)
assert " U HB_FUN_CORAL" in subprocess.check_output(["nm","-D",elf],text=True)
print(json.dumps(dict(case="dynamic",build=p["build"],symbol="HB_FUN_CORAL",gap=r["first_missing"])))
PY
