#!/bin/bash
set -euo pipefail

# O destino deve ser um diretório novo, no checkout escolhido pelo operador.
base=4b1fbdf964b8520ccd3a03d710512e50df682f53
checkout=$(git rev-parse --show-toplevel)
scripts=$(cd "$(dirname "$0")" && pwd)
mkdir -- "${1:?informe um diretório novo de controle}"
control=$(cd "$1" && pwd)
mkdir "$control"/{source,tools,records,home}
git -C "$checkout" archive "$base" | tar -x -C "$control/source"
git -C "$checkout" ls-tree -r "$base" -- src include config utils tests > "$control/blobs"
python3 - "$control" <<'PY'
import hashlib
import sys
from pathlib import Path

control = Path(sys.argv[1])
for line in (control / "blobs").read_text().splitlines():
    info, name = line.split("\t")
    data = (control / "source" / name).read_bytes()
    # O arquivo .gitattributes materializa CRLF nos BAT do export.
    if name.endswith(".bat"):
        data = data.replace(b"\r\n", b"\n")
    digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if digest != info.split()[2]:
        raise SystemExit(f"blob divergente: {name}")
print("Blobs oficiais verificados:", len((control / "blobs").read_text().splitlines()))
PY
install -m 755 "$scripts/capture-gcc.py" "$control/tools/gcc"
cd "$control/source"
start=$(date +%s)
env -i HOME="$control/home" PATH="$control/tools:/usr/bin:/bin" LC_ALL=C \
    GIT_CEILING_DIRECTORIES="$checkout" HARBOUR_CAPTURE="$control/records" \
    make -j"${JOBS:-8}" HB_PLATFORM=linux HB_COMPILER=gcc \
    HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no HB_BUILD_VERBOSE=yes > "$control/build.log" 2>&1
printf 'build_seconds=%s\n' "$(( $(date +%s) - start ))"
python3 - "$control" <<'PY'
import json
import sys
from pathlib import Path

control = Path(sys.argv[1])
recipes = [json.loads(path.read_text()) for path in sorted((control / "records").iterdir())]
for recipe in recipes:
    path = Path(recipe["file"])
    for arg in recipe["arguments"]:
        if arg.startswith("-I") and len(arg) > 2:
            header = (Path(recipe["directory"]) / arg[2:]).resolve()
            if not header.is_relative_to(control / "source") and not header.is_relative_to("/usr/include"):
                raise SystemExit(f"include externo inesperado: {header}")
            if not header.is_dir():
                raise SystemExit(f"include ausente: {header}")
    if not path.is_relative_to(control / "source") or not path.is_file():
        raise SystemExit(f"origem inesperada: {path}")
for profile, multithreaded in (("st", False), ("mt", True)):
    selected = [
        recipe for recipe in recipes
        if ("-DHB_MT_VM" in recipe["arguments"]) == multithreaded
        or Path(recipe["directory"]).relative_to(control / "source").parts[:2] != ("src", "vm")
    ]
    destination = control / profile
    destination.mkdir()
    (destination / "compile_commands.json").write_text(json.dumps(selected, indent=2) + "\n")
    print(profile, len(selected))
PY
