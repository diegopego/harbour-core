#!/bin/bash
set -euo pipefail
D=$1
r=$2
prefix=$3
phase=$4
a=$5
s=$(realpath "$(dirname "$0")")
sed -e "s|^T=.*|T=$r/R1|" -e "/^python3 -B experiments/,+1c ln -s $prefix \"\$D/prefix\"" "$r/R1/replay.sh" >"$D/r1.sh"
bash "$D/r1.sh" >"$D/r1.log"
p=$(head -1 "$D/r1.log")
sed "s|experiments/upstream-intelligence/76-80-diagnostics/policy.py|$a/policy.py|" "$r/R2/cases.py" >"$D/r2.py"
cp "$r/R2/a.prg" "$D/a.prg"
python3 "$D/r2.py" "$prefix" >"$D/r2.log"
python3 -u "$s/probe.py" "$D" "$r" "$p" "$a/policy.py" "$phase" >"$D/$phase.txt"
grep -E '^[013] ' "$D/r2.log" >>"$D/$phase.txt"
sed -i "s/ *$//" "$D/$phase.txt"
if [[ $phase = before ]]; then
 cmp "$s/before.txt" "$D/before.txt"
else
 guard=$prefix/lib/hbci/current/guard.py
 for tag in firsta hfirsta firstc c2 h2; do python3 "$guard" <"$p/log/$tag"; done
 for tag in firstb hfirstb rc okb hokb noa hnoa cross; do
   if python3 "$guard" <"$p/log/$tag"; then exit 1; fi
 done
 python3 "$s/gate.py" "$D" "$prefix/bin/hbci" >"$D/gate.log"
 mkdir "$D/migration"
 python3 "$a/migrate.py" "$D/migration" "$prefix/bin/hbci" unused --authority >"$D/migration.json"
fi
