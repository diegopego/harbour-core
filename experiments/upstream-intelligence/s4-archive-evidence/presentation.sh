#!/bin/bash
set -euo pipefail
d=$1
t=experiments/upstream-intelligence/s3-native-evidence
# Same five boundaries, archive slot, and one additional tool.
cp "$t/boundary.py" "$d/"
sed -e "s/'build-product','--all-units'/'build-product','--all-units','--archive','libhbrtl.a','--archive','libhbvm.a','--archive','libhbrdd.a','--archive','libhbpp.a'/" \
    -e "s/'147','4'/'111','4'/" \
    -e '/^provider =/,+2c\provider = row["product_selection"]\nassert row["decision"]=="link-proven" and provider["member"]["name"]=="console.o"' \
    -e "s/provider\['position'\], provider\['entry'\]/row['archive_candidates']/" \
    -e "s/'objcopy','ld','gcc'/'objcopy','ld','gcc','bwrap'/" \
    "$t/presentation.py" >"$d/presentation.py"
for mode in clean hbmk2 harbour; do
    python3 -B "$d/presentation.py" "$d" "$mode"
done
sed -e 's@>"$dir/messages"@>/dev/null@' -e 's@^echo "$tool" >>@echo "$tool" 2>/dev/null >>@' "$t/noise.sh" >"$d/noise.sh"
for mode in ld objcopy gcc bwrap; do
    bash "$d/noise.sh" "$d" "$mode" python3 -B "$d/presentation.py" "$d" "$mode"
done
