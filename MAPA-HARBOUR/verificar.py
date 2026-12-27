"""Confere o inventário do mapa contra a árvore Git fixada. Somente leitura."""
import csv
import pathlib
import subprocess
import sys
from collections import Counter

REV = "4b1fbdf964b8520ccd3a03d710512e50df682f53"
if len(sys.argv) != 2:
    sys.exit("Uso: python3 verificar.py CAMINHO_DO_CORE")
with pathlib.Path(__file__).with_name("inventario.tsv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
expected = {r["caminho"]:r["git_blob"] for r in rows}
counts = Counter(r["bloco"] for r in rows)
if len(expected) != len(rows) or len(rows) != 3840 or set(counts) != {f"B{i:03d}" for i in range(1,173)}:
    sys.exit("Inventário inconsistente")
raw = subprocess.check_output(["git","-C",sys.argv[1],"ls-tree","-r","-t","-z",REV])
actual = {}
dirs = 0
for item in raw.split(b"\0"):
    if not item:
        continue
    meta, name = item.split(b"\t",1)
    mode, kind, sha = meta.decode().split()
    if kind == "tree":
        dirs += 1
    elif kind == "blob":
        actual[name.decode()] = sha
    else:
        sys.exit("Objeto inesperado: " + repr(item))
bad = sorted(k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k))
if bad or dirs != 298:
    sys.exit(f"Divergências: {len(bad)}, pastas: {dirs}. Amostra: {bad[:10]}")
print(f"OK {REV}: {len(actual)} arquivos, {dirs} subpastas, {len(counts)} microblocos")
