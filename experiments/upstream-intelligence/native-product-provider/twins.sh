#!/bin/bash
# Equal products do not identify an archive.
set -eu
hb=$PWD/bin/linux/gcc/hbmk2
mkdir "$1/twins"
cd "$1/twins"
printf 'FUNCTION Main()\n   RETURN Orbit()\n' >main.prg
printf 'main.prg\nchoice.hbc\n' >app.hbp
printf 'FUNCTION Orbit()\n   RETURN 1\n' >star.prg
"$hb" -quiet -run- -hblib -oleft star.prg >/dev/null
cp libleft.a libright.a
q=("$1/p/bin/hbci" --project "$PWD" --state-dir "$1/twin-state" --profile twins)
for lib in left right; do
    echo "libs=$lib" >choice.hbc
    if [[ $lib == left ]]; then
        "${q[@]}" init --hbp app.hbp --hbmk2 "$hb" >/dev/null
        "${q[@]}" index >/dev/null
    else
        "${q[@]}" update >/dev/null
    fi
    b=$("${q[@]}" build-product --unit main.prg | python3 -c 'import sys,json; print(json.load(sys.stdin)["build"])')
    "${q[@]}" product-provider --at main.prg 2 11 --build "$b" >"$lib.json"
done
python3 - <<'PY'
from pathlib import Path
import json
a,b = [json.load(open(n+'.json')) for n in ['left','right']]
assert a['build']!=b['build']
assert a['product']['sha256']==b['product']['sha256']
for p,lib in [(a,'libleft.a'),(b,'libright.a')]:
    claim=p['rows'][0]['product_selection']
    assert Path(claim['archive']).name==lib and claim['member']=='star.o'
    assert claim['provider'] in Path(p['map']).read_text()
print(json.dumps(dict(case='twins',product=a['product']['sha256'],left=a['build'],right=b['build'])))
PY
