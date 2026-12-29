"""Oracles are assembled before invoking the installed program in a separate mount."""
import hashlib
import json
from pathlib import Path
import random
import secrets
import subprocess
import sys
import time

lab = Path(__file__).resolve().parent
core = lab.parents[2]
area = Path(sys.argv[1])
seed = int(sys.argv[2]) if len(sys.argv) > 2 else secrets.randbits(48)
rng = random.Random(seed)
prefix = (area / "current").resolve()
work = area / f"fresh-{seed}"
root = work / "source"
root.mkdir(parents=True)
state = work / "index"
client = work / "client"
subprocess.run([core / "bin/linux/gcc/hbmk2", prefix / "lib/hbci/current/expression-client.prg",
                "-gtcgi", "-quiet", "-o" + str(client)], check=True, cwd=work, capture_output=True)
report = dict(seed=seed, samples=[], cases=[], indices={})
mount = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
         "--tmpfs", core / "experiments", "--tmpfs", "/tmp", "--ro-bind", prefix, prefix,
         "--bind", work, work, "--setenv", "TMPDIR", "/tmp"]


def cli(*args, via=False):
    app = prefix / "bin/hbci"
    cmd = ([client, app, root, state, profile, *args[2:]] if via else
           [app, "--project", root, "--state-dir", state, "--profile", profile, *args])
    start = time.perf_counter()
    p = subprocess.run([*mount, "--", *cmd], capture_output=True, cwd=work, timeout=120)
    elapsed = round(1000 * (time.perf_counter() - start), 3)
    assert p.returncode in (0, 3), (args, p.stdout, p.stderr)
    if args[0] == "expression-origin":
        report["samples"].append([elapsed, len(p.stdout)])
    return json.loads(p.stdout)


def index(files):
    cli("init", "--mode", "0", *(a for f in files for a in ("--file", f)))
    result = cli("index")
    assert result["summary"]["accepted"] == len(files), result
    report["indices"][profile] = result["update_ms"]


def check(f, line, column, expected):
    args = ("expression-origin", "--at", f, str(line), str(column))
    result = cli(*args)
    row, = result["rows"]
    assert row["decision"] == expected, (args, expected, row)
    assert row["execution"] == "not-observed" and row["first_missing"]
    assert cli(*args, via=True)["rows"] == [row]
    detail, = cli("expression-origin", "--id", row["id"], "--details")["rows"]
    assert detail["id"] == row["id"] and detail["origins"][str(row["origin"])]["interval"] == [
        row["site"]["start"], row["site"]["end"]]
    report["cases"].append(row)
    return row


def hashes():
    return {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in work.rglob("*") if p.is_file()}


for f in ("pair.prg", "reserve.prg", "choice.prg"):
    (root / f).write_bytes((lab / "fixtures" / f).read_bytes())
profile = "fixed"
index(["pair.prg", "reserve.prg", "choice.prg"])
before = hashes()
for f, decisions in (("pair.prg", ("reduced", "symbol-selected")),
                     ("reserve.prg", ("symbol-selected", "reduced")),
                     ("choice.prg", ("reduced", "discard-false"))):
    line = (root / f).read_bytes().splitlines()[1]
    for pos, decision in zip([line.index(b"Chr"), max(line.rfind(b"Chr"), line.find(b"Other"))], decisions):
        check(f, 2, pos + 1, decision)
assert before == hashes()

profile = "new"
variable, routine, callee = [f"v{rng.randrange(10**8)}" for _ in range(3)]
header = root / "option.ch"
header.write_text("#define NUMBERX 65\n")
pad = " " * rng.randrange(2, 18)
lines = ['#include "option.ch"', f"FUNCTION {routine}( {variable} )",
         "// Chr( 99 ) " + variable + " /* fake */", pad + "RETURN { ;"]
plan = []


def add(parts):
    text = pad + "  "
    for part in parts:
        if isinstance(part, tuple):
            part, decision = part
            plan.append((len(lines) + 1, len(text.encode()) + 1, decision))
        text += part
    lines.append(text + ", ;")


add([("Chr( NUMBERX )", "reduced"), " + ", ("Chr( 65 )", "reduced"), " + ",
     (f"Chr( {variable} )", "symbol-selected")])
add([(callee + "( ", "symbol-selected"), (callee + "( ", "symbol-selected"),
     ("Chr( 64 + 1 )", "reduced"), " ) )"])
add(["iif( .T., ", (callee + "( 1 )", "symbol-selected"), ", ", (callee + "( 2 )", "discard-false"), " )"])
add(["iif( .F., ", (callee + "( 1 )", "discard-true"), ", ", (callee + "( 2 )", "symbol-selected"), " )"])
lines.append(pad + "0 }")
file = "sample.prg"
source = root / file
source.write_text("\n".join(lines) + "\n")
report["source"] = source.read_text()
index([file])
before = hashes()
rows = [check(file, *case) for case in plan]
assert len({r["id"] for r in rows}) == len(rows)
assert [rows[i]["steps"][-1]["literal"] for i in (0, 1, 5)] == ["41"] * 3
assert not cli("expression-origin", "--at", file, "3", "4")["rows"]
reply = cli("rename-preview", "--at", file, "2", str(lines[1].index(variable) + 1), "--to", "Replacement")
assert reply["decision"] == "refused" and "diff" not in reply
report["negative"] = reply
assert before == hashes()
header.write_text("#define NUMBERX 66\n")
assert cli("expression-origin", "--id", rows[0]["id"])["state"] == "stale"
cli("update")
assert not cli("expression-origin", "--id", rows[0]["id"]).get("rows")
assert check(file, *plan[0])["steps"][-1]["literal"] == "42"
report["disk_bytes"] = sum(p.stat().st_size for p in state.rglob("*") if p.is_file())
print(json.dumps(report, ensure_ascii=False))
