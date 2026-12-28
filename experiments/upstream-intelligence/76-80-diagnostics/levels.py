"""Build the mixed fixture without running it. Gate only after the build."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter

from migration import pin

area, cli, client = map(Path, sys.argv[1:])
lab = Path(__file__).resolve().parent
root = lab.parents[2]
hbmk = root / "bin/linux/gcc/hbmk2"
src = area / "mixed"
shutil.copytree(lab / "fixtures", src)
product, config, state = area / "app", area / "policy.json", area / "state"
report = {}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def build():
    start = perf_counter()
    p = subprocess.run([hbmk, "app.hbp", "-quiet", "-rebuild", "-o"+str(product),
                        "-workdir="+str(area/"work")], cwd=src, capture_output=True, check=True)
    elapsed = round(1000*(perf_counter()-start), 3)
    assert b"W0003" in p.stdout+p.stderr
    return dict(product=digest(product), stdout=p.stdout.decode(), stderr=p.stderr.decode()), elapsed


def ask(folder, profile, *args):
    return json.loads(subprocess.check_output([cli, "--project", folder, "--profile", profile,
                                              "--state-dir", state, *args]))


def index(folder, profile, descriptor, count):
    ask(folder, profile, "init", "--hbp", descriptor, "--hbmk2", hbmk)
    cold = ask(folder, profile, "index")
    warm = ask(folder, profile, "update")
    assert cold["summary"]["accepted"] == warm["summary"]["reused"] == count, (cold,warm)
    return dict(cold=cold, warm=warm)


def gate(label, rows, expected, folder=src, profile="mix", tool=cli):
    config.write_text(json.dumps(rows))
    start = perf_counter()
    proc = subprocess.run([sys.executable, lab/"policy.py", config, folder, profile, state, "--cli", tool],
                          capture_output=True)
    assert proc.returncode == expected, (label, proc.returncode, proc.stdout[:600], proc.stderr)
    result = json.loads(proc.stdout)
    report[label] = dict(code=proc.returncode, ms=round(1000*(perf_counter()-start),3),
                         bytes=len(proc.stdout), stderr=proc.stderr.decode(),
                         **{k:v for k,v in result.items() if k != "audit"})
    return result


before = {p.name:digest(p) for p in src.iterdir()}
reference, cost = build()
report["control"] = dict(build_ms=cost, **reference)
report["mixed"] = index(src, "mix", "app.hbp", 2)
selected = dict(project=str(src), profile="mix", name="Str", unit="module.prg", level="block")
missing = area/"absent"
for level in ("off","audit","warn","block"):
    rebuilt, cost = build()
    assert rebuilt == reference
    reply = gate(level, [dict(selected,level=level)], int(level=="block"), tool=missing if level=="off" else cli)
    report[level]["build_ms"] = cost
    assert bool(report[level]["stderr"]) == (level == "warn")
    if level != "off":
        assert len(reply["violations"]) == 1 and reply["audit"]["scope"]["unit"] == "module.prg"
        assert reply["audit"]["rows"][0]["anchor"]["caller"] == "SHOWCOST"
baseline = dict(audit=reply["audit"], digest=pin(reply["audit"]))
gate("accepted_debt", [dict(selected,baseline=baseline)], 0)
check = dict(selected, baseline=baseline, existing="check")
waiver = dict(origin="synthetic-test", reason="controlled ShowCost example", until="2099-01-01",
              occurrence=reply["audit"]["rows"][0]["occurrence"], baseline=baseline["digest"])
gate("waived", [dict(check, exceptions=[waiver])], 0)
gate("expired", [dict(check, exceptions=[dict(waiver, until="2000-01-01")])], 1)
gate("bad_pin", [dict(check, baseline=dict(baseline, digest="wrong"))], 3)
gate("invalid", [dict(selected,level="deny")], 2)
gate("tool", [selected], 5, tool=missing)
gate("other_profile", [selected], 0, profile="legacy", tool=missing)
gate("other_project", [selected], 0, folder=root, tool=missing)
gate("different_rule", [dict(selected,name="Upper")], 0)
rolled, cost = build()
assert rolled == reference and before == {p.name:digest(p) for p in src.iterdir()}
report["rollback"] = dict(build_ms=cost, product=rolled["product"], sources=before)
macro = area / "macro"
macro.mkdir()
shutil.copyfile(lab.parent/"71-75-refactor/fixtures/dynamic.prg", macro/"dynamic.prg")
ask(macro, "dynamic", "init", "--file", "dynamic.prg", "--mode", "0")
ask(macro, "dynamic", "index")
strict = dict(selected, project=str(macro), profile="dynamic", unit="dynamic.prg", require_coverage=True)
gap = gate("coverage", [strict], 3, macro, "dynamic")
assert gap["violations"] == [] and "dynamic.macro" in gap["audit"]["gaps"]
report["coverage"]["gaps"] = gap["audit"]["gaps"]
assert gate("optional", [dict(strict, require_coverage=False)], 0, macro, "dynamic")["certification"] == "unavailable"
(macro/"dynamic.prg").write_text("FUNCTION Broken(\n")
assert gate("stale", [strict], 3, macro, "dynamic")["audit"]["state"] == "stale"
ask(macro, "dynamic", "update")
assert not gate("failed_build", [strict], 3, macro, "dynamic")["violations"]
descriptor = "utils/hbi18n/hbi18n.hbp"
prg = "utils/hbi18n/hbi18n.prg"
report["intl"] = index(root, "intl", descriptor, 1)
real = dict(project=str(root), profile="intl", unit=prg, name="Len", level="audit")
for name, expected in (("Len",[78,102,125,255,271]), ("hb_StrFormat",[159,202,276,325])):
    page = ask(root, "intl", "audit", "--unit", prg, "--name", name)
    via = json.loads(subprocess.check_output([client, cli, root, state, "intl","audit",prg,name]))
    assert page["rows"] == via["rows"] and page["scope"] == via["scope"] and page["gaps"] == via["gaps"]
    lines = [r["line"] for r in page["rows"]]
    assert lines == expected, lines
    assert any(p.endswith("/directry.ch") for p in page["scope"]["dependencies"])
    if name == "Len":
        report["intl"]["audit"] = page
    else:
        report["reserved"] = dict(lines=lines, gaps=page["gaps"])
gate("selective", [selected,real], 0, root, "intl")
gate("ordinary", [selected,real], 1)
assert gate("strict_real", [dict(real,level="block",require_coverage=True)], 3,
            root, "intl")["certification"] == "unavailable"
print(json.dumps(report, ensure_ascii=False, indent=2).replace(str(area), "$AREA").replace(str(root), "$CORE"))
