"""Falsification against the installed transport and a separate native build."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

area = Path(sys.argv[1])
release = (area / "current/lib/hbci/current").resolve()
core = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(release))
from live import recipe, invoke, sha
from transport import decode, checksum, Rejected

out = area / "mutations"
out.mkdir()
source = core / "src/rtl/alert.prg"
config = recipe(area, source, [core / "include"], [], 0, installation=release, cwd=core)
manifest = json.loads((release / "build/build.json").read_text())
report = {}
for label, variant, observe in (("official", "reference", False), ("off", "observed", False),
                                ("on", "observed", True), ("another", "observed", True)):
    run = uuid4().hex
    events = out / (label + ".tsv")
    result, products, _, ms = invoke(config, manifest["binaries"][variant]["path"], out / label,
                                     run if observe else None, events if observe else None)
    assert result.returncode == 0
    comparison = dict(products={name: sha(data) for name, data in products.items()},
                      stdout=sha(result.stdout), stderr=sha(result.stderr))
    if label == "official":
        baseline = comparison
    assert comparison == baseline
    report[label] = dict(comparison, ms=ms)
    if observe:
        raw = events.read_bytes()
        decode(raw, run, config, 0)
        rows = [r.split(b"\t") for r in raw.splitlines()[:-1]]
        if label == "on":
            first = rows

folds = [i for i, row in enumerate(rows) if row[0] == b"transition" and row[5] == b"reduce-out"
         and row[-1] == b"0a"]
assert len(folds) == 3
i, j, _ = folds


def reject(name, changed):
    body = b"".join(b"\t".join(row) + b"\n" for row in changed)
    payload = body + f"end\t{len(changed)}\t{checksum(body)}\t0\n".encode()
    try:
        decode(payload, run, config, 0)
    except Rejected as error:
        report[name] = str(error)
    else:
        raise AssertionError(name)


for name, column in (("id", 2), ("owner", 3), ("origin", 4)):
    changed = deepcopy(rows)
    assert rows[i][column] != rows[j][column]
    changed[i][column], changed[j][column] = rows[j][column], rows[i][column]
    reject(name, changed)
reject("mixed", rows[:i] + [first[i]] + rows[i+1:])
reject("missing", rows[:i] + rows[i+1:])

for version in ("current", "removed", "fault"):
    def cli(*args):
        cmd = [area / version / "bin/hbci", "--project", core, "--state-dir", out / version,
               "--profile", "control", *args]
        proc = subprocess.run(cmd, capture_output=True, env={"PATH": "/usr/bin:/bin", "INJECT": "transition\t"})
        assert proc.returncode in (0, 3), proc.stderr
        return json.loads(proc.stdout)

    unit = str(source.relative_to(core))
    cli("init", "--file", unit, "--mode", "0", "-I", core / "include")
    assert cli("index")["summary"]["accepted"] == 1
    answers = [cli("expression-origin", "--at", unit, str(line), str(col))["rows"][0]
               for line, col in ((51,40), (113,27), (113,35), (113,56), (116,43))]
    report[version] = answers
    if version == "current":
        assert [r["decision"] for r in answers] == ["reduced", "bound", "message", "reduced", "reduced"]
    else:
        reply = cli("rename-preview", "--at", unit, "28", "37", "--to", "cNormal")
        assert reply["decision"] == "refused" and "diff" not in reply and "changes" not in reply, reply
        report[version + "_preview"] = reply
        if version == "removed":
            assert all(answers[k]["decision"] == "unobserved" for k in (0, 3, 4))
print(json.dumps(report, ensure_ascii=False))
