#!/bin/bash
# Weak alternative pulled for a second symbol. No subject execution.
set -eu
d=$1
hb=$PWD/bin/linux/gcc/hbmk2
mkdir "$d/weak"
cd "$d/weak"
cat >main.prg <<'PRG'
FUNCTION Main()
   RETURN Atlas() + Cable()
PRG
printf 'main.prg\nextra.hbc\n' >weak.hbp
echo 'libs=primary spare' >extra.hbc
echo 'void HB_FUN_ATLAS(void) {}' >strong.c
cat >other.c <<'C'
__attribute__((weak)) void HB_FUN_ATLAS(void) {}
void HB_FUN_CABLE(void) {}
C
gcc -c strong.c other.c
ar rcs libprimary.a strong.o
ar rcs libspare.a other.o
q=("$d/p/bin/hbci" --project "$PWD" --state-dir "$d/ws" --profile weak)
"${q[@]}" init --hbp weak.hbp --hbmk2 "$hb" >/dev/null
"${q[@]}" index >/dev/null
b=$("${q[@]}" build-product --unit main.prg | python3 -c 'import sys,json; print(json.load(sys.stdin)["build"])')
for col in 11 21; do
    "${q[@]}" product-provider --at main.prg 2 "$col" --build "$b" >"$col.json"
done
python3 - <<'PY'
import json
from pathlib import Path
a,c = [json.load(open(str(n)+'.json')) for n in [11,21]]
atlas, cable = a['rows'][0], c['rows'][0]
assert a['build']==c['build']
assert cable['product_selection']['member']=='other.o'
assert sorted(o['nm_type'] for o in atlas['local_archive_offers'])==['T','W']
choice=atlas['product_selection']
assert not choice or choice['member']=='strong.o'
mapping=Path(a['map']).read_text()
assert 'libspare.a(other.o)' in mapping and 'libprimary.a(strong.o)' in mapping
print(json.dumps(dict(case='weak',build=a['build'],atlas=choice and choice['member'],
                      cable='other.o',offers=['T','W'])))
PY
