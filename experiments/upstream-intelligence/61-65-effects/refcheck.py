"""Differential join in a closed batch of uniquely named routines."""
import json
import os
from pathlib import Path
import subprocess
import sys

from isolated import observe

lab = Path(__file__).resolve().parent
root = lab.parents[2]
area, hbmk, cli = map(Path, sys.argv[1:])
area.mkdir()
files = [lab / "fixtures" / (name + ".prg") for name in ("main", "middle", "leaf")]
env = dict(PATH=os.defpath, LC_ALL="C", TMPDIR=str(area), HB_INSTALL_PREFIX=str(root),
           HB_INSTALL_BIN=str(hbmk.parent), HB_INSTALL_INC=str(root / "include"),
           HB_INSTALL_LIB=str(root / "lib/linux/gcc"))
outputs = []
for flag in (False, True):
    work = area / str(flag)
    work.mkdir()
    command = [hbmk, *files, "-gtcgi", "-jobs=1", "-trace", "-gc0", "-inc",
               f"-workdir={work}", f"-o{work}/refs"]
    proc = subprocess.run(command, cwd=area, env=dict(env, **({"HBCI8B": "1"} if flag else {})),
                          capture_output=True, text=True, timeout=60)
    trace = proc.stdout + proc.stderr
    assert proc.returncode == 0, trace
    events = [line.split("\t")[1:] for line in trace.splitlines() if line.startswith("HBCI9\t")]
    assert bool(events) == flag, trace
    outputs.append(observe(work / "refs", "4 4 5 16"))
for file in files:
    assert (area / "True" / file.with_suffix(".c").name).read_bytes() == (
        area / "False" / file.with_suffix(".c").name).read_bytes()


def query(*args):
    return json.loads(subprocess.check_output([cli, "--project", files[0].parent, "--profile", "refs",
                                               "--state-dir", area / "state", *args]))


query("init", "--mode", "0", *(part for f in files for part in ("--file", f.name)))
assert query("index")["summary"]["accepted"] == 3
joined = []
for name in ("MAIN", "RELAY"):
    page = query("value-flow", "--name", name, "--call-depth", "0", "--limit", "100")
    refs = [node for node in page["rows"] if node["kind"] == "reference"]
    assert [[name, str(n["slot"]), n["name"]] for n in refs] == [e for e in events if e[0] == name]
    joined.extend(dict(native=[name, n["slot"], n["name"]], final=n["offset"], id=n["id"]) for n in refs)
assert len(joined) == len(events) == 6
print(json.dumps(dict(joined=joined, sessions=outputs, per_build=dict(hbmk2_processes=1,
                 prg_compilations=3), index=dict(compiler_processes=3, prg_compilations=3)), indent=2))
