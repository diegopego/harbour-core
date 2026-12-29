"""Summarize installed responses. Investigate the refused unit outside the query."""
import json
from pathlib import Path
from statistics import median
import sys

area = Path(sys.argv[1])
root = Path(__file__).resolve().parents[3]


def read(path):
    return json.loads(path.read_text())


def write(name, value):
    (area / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


manifest = {}
for name in ("base", "current"):
    release = (area / name / "lib/hbci/current").resolve()
    build = read(release / "build/build.json")
    manifest[name] = dict(version=read(release / "release.json")["version"], release=release.name,
                          abi=build["observer_abi"], core=build["base"], instrument=build["instrument_sha256"],
                          binaries={k: v["sha256"] for k, v in build["binaries"].items()}, tools=build["tools"])
assert manifest["base"]["binaries"]["reference"] == manifest["current"]["binaries"]["reference"]
assert [v["abi"] for v in manifest.values()] == [12, 13]
write("manifest.json", manifest)

after = read(area / "after.json")
accepted = [r for unit in after.values() for r in unit["rows"] if "edits" in r]
assert after["savebuff"]["rows"][0]["site"][:2] == [49, 26]
assert after["savebuff"]["rows"][0]["edits"] == 4
assert len(accepted) == 25 and all(r["pp"] for r in accepted)
print(len(accepted), "previews,", sum(r["edits"] for r in accepted), "edits")
print("median ms", median(r["ms"] for r in accepted),
      [median(r["runs_ms"][i] for r in accepted) for i in range(3)])

# Inspect the actual pre-reduction evidence without bypassing decode or issuing a diff.
sys.path.insert(0, str(release))
from live import recipe
from preview import compile_pair

source = root / "src/rtl/alert.prg"
config = recipe(area, source, [root / "include"], [], 0, installation=release, cwd=root)
diag = area / "diagnosis"
diag.mkdir()
facts, receipt = compile_pair(diag, "baseline", config, build["binaries"]["reference"],
                              source.read_bytes(), False)
write("alert.json", dict(run=receipt, gaps=facts["gaps"],
                         unknown=[r for r in facts["references"] if r["access"] == "U"]))
