"""Sequential paired trials. One invocation of each compiler per target and variant."""
from pathlib import Path
from statistics import median
import json
import subprocess
import sys

lab = Path(__file__).resolve().parent
core = lab.parents[2]
t = Path(sys.argv[1])
release = (t/"current/lib/hbci/current").resolve()
sys.path.insert(0, str(release))
from live import recipe, invoke, sha
old = lab.parent/"native-expressions/results"
sites = json.loads((old/"after.json").read_text())
audit = []
for previous, actual in zip((old/"audit.jsonl").read_text().splitlines(), (t/"audit.jsonl").read_text().splitlines(), strict=True):
    a,b = json.loads(previous),json.loads(actual)
    del a["streams"], b["streams"]
    assert a == b
    audit.append(b)
assert len(audit) == 41 and sum(len(r["edits"]) for r in audit) == 210
out = t/"timing"
out.mkdir()
configs = {}
manifest = {}
for version in ("base","current"):
    installed = (t/version/"lib/hbci/current").resolve()
    meta = json.loads((installed/"build/build.json").read_text())
    manifest[version] = dict(abi=meta["observer_abi"], tools=meta["tools"], instrument=meta["instrument_sha256"],
                             binaries={k: v["sha256"] for k,v in meta["binaries"].items()})
    for name, source in sites.items():
        unit = "src/rtl/"+name+".prg"
        assert sha((core/unit).read_bytes()) == source["sha256"]
        cmd = [installed/"run", "--project",core,"--state-dir",out/version,"--profile",name]

        def cli(*args):
            return json.loads(subprocess.check_output([*cmd,*args]))

        cli("init","--file",unit,"--mode","0","-I",core/"include")
        data = cli("index","--details")
        assert data["summary"]["accepted"] == 1
        if name == "savebuff":
            for line, column in [(51,12),(56,7)]:
                query = cli("expression-origin" if version == "base" else "call-relations",
                            "--at",unit,str(line),str(column))
                row, = query["rows"]
                assert row["expanded"] == "HB_BPEEK"
                if version == "current":
                    assert not row["provider"] and row["arguments"]
                (out/f"{version}-{line}.json").write_text(json.dumps(row).replace(str(core),"$CORE"))
        if name != "alert":
            # Each ABI has its own runtime and manifest.
            cfg = recipe(out, core/unit, [core/"include"], [], 0, installation=release, cwd=core)
            cfg["compiler"] = meta["binaries"]["observed"]
            configs[version,name] = cmd, cfg, meta["binaries"]
assert manifest["base"]["binaries"]["reference"] == manifest["current"]["binaries"]["reference"]
rows = []
for trial in range(3):
    for name, source in sites.items():
        if name == "alert":
            continue
        for row in source["rows"]:
            line,col,_,_,_,_,dest = row["site"]
            for version in (("base","current") if trial%2 == 0 else ("current","base")):
                cmd,cfg,binaries = configs[version,name]
                sample = dict(trial=trial, unit=name, at=[line,col], version=version)
                for label, binary, enabled in (("reference","reference",False), ("off","observed",False), ("on","observed",True)):
                    stream = out/"events"
                    result, products, _, ms = invoke(cfg, binaries[binary]["path"], out/f"p{len(rows)}-{label}",
                                                     "3"*32 if enabled else None, stream)
                    current = (result.returncode,result.stdout,result.stderr,products)
                    assert not result.returncode
                    if label == "reference":
                        baseline = current
                    assert current == baseline
                    sample[label] = ms
                sample["bytes"] = stream.stat().st_size
                reply = cli("rename-preview","--at", "src/rtl/"+name+".prg",str(line),str(col),"--to",dest)
                assert reply["decision"] == "preview" and len(reply["changes"]) == row["edits"]
                sample["preview"] = reply["ms"]
                rows.append(sample)
assert len(rows) == 150
summary = {v:{k:median(r[k] for r in rows if r["version"] == v)
              for k in ("reference","off","on","bytes","preview")} for v in manifest}
print(json.dumps(dict(manifest=manifest, summary=summary, samples=rows),ensure_ascii=False))
