#!/usr/bin/env bash
set -euo pipefail
lab=$(cd "$(dirname "$0")" && pwd)
root=$(git -C "$lab" rev-parse --show-toplevel)
area=$(mktemp -d /tmp/hbci-types-bindings.XXXXXXXX)
trap 'rm -rf -- "$area"' EXIT
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
project=$area/project
mkdir -p "$project"
cp "$lab/fixtures/catalog.prg" "$project/catalog.prg"
python3 "$lab/../hbci/install.py" install --prefix "$area/prefix" --compiler-source "$root" >"$area/install.json"
cli=( "$area/prefix/bin/hbci" --project "$project" --state-dir "$area/state" --profile abi10-direct )
"${cli[@]}" version >"$area/version.json"
"${cli[@]}" init --file catalog.prg -I "$root/include" >"$area/init.json"
"${cli[@]}" index --details >"$area/index.json"
"${cli[@]}" symbols --unit catalog.prg --details >"$area/symbols.json"
"${cli[@]}" explain --unit catalog.prg --details >"$area/explain.json"
"${cli[@]}" classes --unit catalog.prg --details >"$area/classes.json"
python3 - "$lab/annotations.json" "$project/catalog.prg" "$area" <<'PY'
import hashlib
import json
from pathlib import Path
import sys

authored, source, area = map(Path, sys.argv[1:])
metadata = json.loads(authored.read_text())
docs = {p.stem: json.loads(p.read_text()) for p in sorted(area.glob("*.json"))}
rows = docs["symbols"]["rows"]
bindings = []
# Exact sites written by the fixture author. The ABI 10 provides the target IDs.
for role, line, column in (("parameter", 14, 18), ("local", 15, 10), ("local", 20, 10)):
    declaration, = [r for r in metadata["targets"] if r["role"] == role and r["line"] == line]
    target, = [r for r in rows if r["site"][1:3] == [line, column]]
    assert target["kind"] == role.upper()
    bindings.append({"operator_declaration": declaration, "official_target": target,
                     "type_evidence": "operator-declared"})
assert len({r["official_target"]["id"] for r in bindings}) == 3
assert len({r["official_target"]["owner"] for r in bindings if r["official_target"]["kind"] == "LOCAL"}) == 2
assert not docs["classes"]["rows"]
for row in docs["explain"]["rows"]:
    provenance = row.pop("provenance")
    row["producer"] = {key: provenance[key] for key in ("config", "transport", "collection")}
print(json.dumps({"profile": "abi10-direct", "unit": "catalog.prg",
                  "unit_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                  "bytes": source.stat().st_size, "local_bindings": bindings,
                  "members": "pending", "returns": "pending", "producer_outputs": docs},
                 ensure_ascii=False, indent=2))
PY
