#!/bin/bash
set -eu
s=$(dirname "$0")
d=$1
python3 -B "$s/presentation.py" "$d" clean
status=0
for mode in hbmk2 harbour; do
  python3 -B "$s/presentation.py" "$d" "$mode" || status=1
done
for mode in ld objcopy gcc; do
  bash "$s/noise.sh" "$d" "$mode" python3 -B "$s/presentation.py" "$d" "$mode" || status=1
done
exit "$status"
