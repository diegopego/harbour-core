"""Compact archive for a completed run. Source paths and session IDs are literal."""
from pathlib import Path
from hashlib import sha256
import json
import statistics
import sys

t, output = map(Path, sys.argv[1:])
output.mkdir(exist_ok=True)


def load(name):
    return json.loads((t / name).read_text())


def save(name, data):
    (output / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def hashes(paths):
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


for filename in ("before.json", "after.json", "profiles.jsonl", "primary.json", "audit.jsonl",
                 "fresh.json", "challenge.json", "mutations.json", "complement.jsonl", "index.json"):
    (output / filename).write_bytes((t / filename).read_bytes())
builds = {}
for version in ("base", "current"):
    data = load(version + "/lib/hbci/current/build/build.json")
    builds[version] = {k: data[k] for k in ("observer_abi", "build_ms", "instrument_sha256", "binaries")}
assert builds["base"]["binaries"]["reference"]["sha256"] == builds["current"]["binaries"]["reference"]["sha256"]
history = {}
for file in ("checked.json", "legacy/277688668631568.json"):
    results = load(file)
    history[file] = {k: v["reason"] for k,v in results.items()
                     if isinstance(v, dict) and v.get("decision") == "refused"}
    assert all("diff" not in results[k] and "changes" not in results[k] for k in history[file])
scale = load("later-reg.json")["scale"]
batch = load("pp-review.json")["results"]["batch"]
rollback = t / "rollback" if (t / "rollback").exists() else t
recipes = load("all.json")["recipes"]
assert len(recipes) == 18
save("compatibility.json", dict(builds=builds, freeze=(t / "freeze.log").read_text().splitlines(),
    authority=load("authority.json"), n1=load("control.json"), legacy=history,
    rollback=[json.loads((rollback / f).read_text()) for f in ("upgrade.json", "stale.json", "rollback.json")],
    original_errors={k: (t/(k+".log")).read_text().splitlines()[-3:] for k in ("regression","runtime_link")},
    projection=(t / "all.log").read_text().splitlines(), recipes=recipes,
    vm=load("later-link.json"), batch={k:batch[k] for k in ("projects", "counts")},
    scale={k:scale[k] for k in ("m19", "core", "rtl", "database_bytes")},
    adoption=load("adoption.json")["mismatches"],
    hashes=hashes(t/name for name in ("storage.json","provenance_queries.json","adoption.json",
        "distribution.json","pp-all.json","pp-review.json","later-reg.json","all.json","parity.log","accept.json"))))
samples = [ms for line in (t/"complement.jsonl").read_text().splitlines()
           for ms in json.loads(line)["samples_ms"]]
print("query median", statistics.median(samples))
for version in ("before","after"):
    rows = [row for file in load(version+".json").values() for row in file["rows"] if "ms" in row]
    print(version, len(rows), sum(r["edits"] for r in rows), statistics.median(r["ms"] for r in rows))
save("hashes.json", hashes(p for p in output.iterdir() if p.name != "hashes.json"))
