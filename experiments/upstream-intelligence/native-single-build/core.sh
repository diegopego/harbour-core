set -eu
d=$1
mkdir "$d/hbtest"
cp utils/hbtest/*.{prg,ch,h,c,hbp} "$d/hbtest/"
q=("$d/p/bin/hbci" --project "$d/hbtest" --state-dir "$d/hbtest-state" --profile core)
"${q[@]}" init --hbp hbtest.hbp --hbmk2 "$PWD/bin/linux/gcc/hbmk2" >"$d/core-init"
"${q[@]}" index >"$d/core-index"
status=0
"${q[@]}" build-product --all-units >"$d/core-build" 2>&1 || status=$?
python3 - "$d" "$status" <<'PY'
import json,sys
from pathlib import Path
d=Path(sys.argv[1])
s=json.loads((d/'core-index').read_text())['summary']
reason=json.loads((d/'core-build').read_text()).get('reason')
assert int(sys.argv[2])==3 and reason=="somente PRGs do plano completo"
assert s["accepted"]==s["eligible"]==13
print(json.dumps(dict(case="hbtest",summary=s,reason=reason)))
PY
mkdir "$d/mixed"
printf 'FUNCTION Main()\n   RETURN 1\n' >"$d/mixed/start.prg"
echo 'int sample(void) { return 1; }' >"$d/mixed/helper.c"
printf 'start.prg\nhelper.c\n' >"$d/mixed/test.hbp"
q=("$d/p/bin/hbci" --project "$d/mixed" --state-dir "$d/mixed-state" --profile mixed)
"${q[@]}" init --hbp test.hbp --hbmk2 "$PWD/bin/linux/gcc/hbmk2" >"$d/mixed-init"
"${q[@]}" index >"$d/mixed-index"
status=0
"${q[@]}" build-product --all-units >"$d/mixed-build" 2>&1 || status=$?
test "$status" = 3
cmp "$d/core-build" "$d/mixed-build"
