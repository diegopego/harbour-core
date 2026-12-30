set -euo pipefail
a=$E/80f-80j-native-authority
bash "$a/build.sh" "$D/class"
python3 "$a/static.py" "$D/class" >"$D/static.json"
mkdir "$D/orig"
python3 "$h/tests/replay_install.py" 04a14ccd1e996232e26197fc27cc8dc85c6d8c05 "$D/orig/pkg" "$D/orig/current" >"$D/orig/log"
bash "$t/sample.sh" "$D/orig"
python3 "$t/probe.py" "$D/orig" before >"$D/orig/before"
cmp "$t/before.txt" "$D/orig/before"
