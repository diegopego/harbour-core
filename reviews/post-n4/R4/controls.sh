set -eu
cd "$(dirname "$0")"
for v in c8f9aa4d b7776511
do
    for mode in wireseal wirebind wireout coverage edge step skip swap allcoverage alledge allstep
    do
        case "$mode" in *step|wireout) unit=chr ;; *) unit=pair ;; esac
        for k in "$unit" plain
        do
            status=0
            reply=$(/usr/bin/python3 -B fault.py "$v" "$mode" "$k") || status=$?
            printf '%s %s %s ' "$v" "$mode" "$k"
            printf '%s' "$reply" | python3 -c '
import sys,json
a=json.load(sys.stdin)
print(a["decision"],a.get("reason",""))
assert int(sys.argv[1])=={"preview":0,"refused":3}[a["decision"]]
' "$status"
        done
    done
done
