#!/bin/bash
# Supplementary S3 query on the N6 private RTL recipe, no program execution.
set -euo pipefail
d=$(mktemp -d /tmp/hbci-archives.XXXXXXXX)
mkdir "$d/rtl6"
for file in alert.prg adir.prg; do
  cp "src/rtl/$file" "$d/rtl6/"
  cmp "src/rtl/$file" "$d/rtl6/$file"
done
printf 'PROCEDURE Main()\n   RETURN\n' >"$d/rtl6/driver.prg"
printf 'driver.prg\nalert.prg\nadir.prg\n' >"$d/rtl6/rtl.hbp"
q=("$1/bin/hbci" --project "$d/rtl6" --profile rtl.hbp --state-dir "$d/state")
"${q[@]}" init --hbp rtl.hbp --native-evidence --hbmk2 "$PWD/bin/linux/gcc/hbmk2" >/dev/null
"${q[@]}" index >"$d/index"
"${q[@]}" build-product --all-units >"$d/build"
b=$(python3 -c 'import sys,json;print(json.load(sys.stdin)["build"])' <"$d/build")
"${q[@]}" product-provider --build "$b" --at alert.prg 57 21 >"$d/alert"
"${q[@]}" product-provider --build "$b" --at adir.prg 70 4 >"$d/adir"
python3 -B - "$d" <<'PY'
from pathlib import Path
import sys,json
d=Path(sys.argv[1])
summary=json.loads((d/'index').read_bytes())['summary']
assert summary['discovered']==summary['eligible']==summary['attempted']==summary['accepted']==3
for case in ('alert','adir'):
    page=json.loads((d/case).read_bytes())
    r,=page['rows']
    assert r['decision']=='unknown' and r['product_selection'] is None and r['provider_source'] is None
    print(json.dumps(dict(case=case,build=page['build'],decision=r['decision'],gap=r['first_missing'],
                          symbol=r['entry']['elf_symbol']['name'],offset=r['entry']['relocation']['offset'])))
PY
if [[ -n ${2:-} ]]; then
  for desc in pair/pair.hbp weak/weak.hbp dynamic/app.hbp twins/app.hbp; do
    name=${desc%/*}
    q=("$1/bin/hbci" --project "$2/$name" --profile core --state-dir "$d/hbc")
    "${q[@]}" init --hbp "${desc#*/}" --native-evidence --hbmk2 "$PWD/bin/linux/gcc/hbmk2" >/dev/null
    "${q[@]}" index >"$d/$name.json"
    python3 -B - "$d/$name.json" "$name" <<'PY'
from pathlib import Path
import sys,json
summary=json.loads(Path(sys.argv[1]).read_bytes())['summary']
assert summary['eligible']==0 and 'HBC' in summary['project_refusal']
print(json.dumps(dict(case=sys.argv[2],discovered=summary['discovered'],gap=summary['project_refusal'])))
PY
  done
fi
