"""Write expected physical identities outside the isolated client filesystem."""
import json
from pathlib import Path
import random
import sqlite3
import subprocess
import sys

lab = Path(__file__).resolve().parent
core = lab.parents[2]
t = Path(sys.argv[1])
prefix = t / "current"
work = t / "blind"
root = work / "app"
root.mkdir(parents=True)
state = work / "state"
client = work / "client"
product = "9c5e849a92e4bfc67f8f7aed21ec5340c7396a28"
subprocess.run(["git", "diff", "--exit-code", product, "--", lab.parent/"hbci/hbci_runtime",
                lab.parent/"hbci/install.py"], check=True, cwd=core)
subprocess.run([core/"bin/linux/gcc/hbmk2", prefix/"lib/hbci/current/call-client.prg",
                "-gtcgi", "-quiet", "-o"+str(client)], check=True, cwd=work, capture_output=True)
mount = ["unshare", "-Urn", "bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
         "--tmpfs", core/"experiments", "--tmpfs", "/tmp", "--ro-bind", prefix, prefix,
         "--bind", work, work, "--setenv", "TMPDIR", "/tmp", "--"]
app = prefix/"bin/hbci"
report = dict(product=product, changes=[], boundaries=[], sites=[])
profile = "one"


def cli(*args, via=False, error=False):
    cmd = ([client, app, root, state, profile, *args] if via else
           [app, "--project", root, "--state-dir", state, "--profile", profile, *args])
    run = subprocess.run([*mount, *cmd], cwd=work, capture_output=True, timeout=60)
    if error:
        assert run.returncode == 3, (cmd, run.stdout, run.stderr)
        return json.loads(run.stderr)["reason"]
    assert not run.returncode, (cmd, run.stderr)
    return json.loads(run.stdout)


def index(unit):
    cli("init", "--file", unit, "--mode", "0", "--replace")
    assert cli("index")["summary"]["accepted"] == 1


def at(unit, line, column, both=False):
    pos = [unit, str(line), str(column)]
    result = cli("call-relations", "--at", *pos)
    row, = result["rows"]
    if both:
        assert result == cli(*pos, via=True) == cli(row["id"], via=True)
        assert result == cli("call-relations", "--id", row["id"])
        assert row["id"] == cli("expression-origin", "--at", *pos)["rows"][0]["id"]
    assert row["static_value"] is row["runtime_value"] is row["data_dependence"] is None
    return row


def binding(expr):
    b, = expr["bindings"]
    return b["declaration"]


def receiver(row):
    return binding(row["consumers"][0]["receivers"][0]["expression"])


for unit in ("main.prg", "pair.prg", "cases.prg"):
    (root/unit).write_bytes((lab/"fixtures"/unit).read_bytes())
index("main.prg")
a, b = [at("main.prg", line, 15, True) for line in (3, 8)]
assert binding(a["arguments"][0]["expression"])["line"] == 2
assert a["arguments"][0]["formal"]["id"] == binding(b["arguments"][0]["expression"])["id"]
assert binding(a["returns"][0]["expression"])["id"] == receiver(b)["id"]
assert b["arguments"][0]["formal"]["id"] == binding(b["returns"][0]["operands"][0]["expression"])["id"]
assert receiver(a)["line"] == 3 and receiver(b)["line"] == 8
assert any(p["expression"]["expanded"] == "+" for u in a["same_declaration_uses"] for p in u["parents"])
report["chain"] = [a, b]
profile = "nested"
index("pair.prg")
outer, left, right = [at("pair.prg", 3, c) for c in (11, 17, 31)]
assert [x["expression"]["id"] for x in outer["arguments"]] == [left["id"], right["id"]]
for row, names in ((left, "UV"), (right, "VU"), (at("pair.prg",6,11), "BA")):
    assert "".join(binding(x["expression"])["name"] for x in row["arguments"]) == names
    assert "".join(x["formal"]["name"] for x in row["arguments"]) == "AB"
    report["sites"].append([row["site"]["line"], row["site"]["column"], names, row["provider"]["id"]])
profile = "bounds"
index("cases.prg")
for line, col in enumerate((16,4,4,4,4,4,4,7,21), 2):
    row = at("cases.prg", line, col)
    if line != 3:
        assert not any(a["formal"] for a in row["arguments"])
    else:
        assert row["emissions"][0]["use"] == "discard"
    report["boundaries"].append([line, row["kind"], row["decision"], row["inputs"], row["first_missing"]])
assert row["decision"] == "discard-true" and not row["emissions"]
assert [i["role"] for i in report["boundaries"][2][3]] == ["omitted", "nil"]

profile = "fresh"
seed = int(sys.argv[2])
rng = random.Random(seed)
names = ["V%08X" % x for x in rng.sample(range(2**32), 8)]
rng.shuffle(names)
f,g,p,q,u,v,x,y = names
header = root/"flags.ch"
header.write_text("#define FACT 5\n")
file = root/"blind.prg"
pad = " " * rng.randint(1, 9)
lines = ['#include "flags.ch"', 'PROCEDURE Main()', f'{pad}LOCAL {u} := 1, {v} := 1',
         f'{pad}// {g}( {u} )', f'{pad}LOCAL {x} := {f}( {u} )', f'{pad}LOCAL {y} := {g}( {v} )',
         f'{pad}IF .F.', f'{pad}   {f}( {v} )', f'{pad}ENDIF', '   RETURN',
         f'STATIC FUNCTION {g}( {q} )', f'{pad}RETURN {q} + FACT',
         f'STATIC FUNCTION {f}( {p} )', f'{pad}RETURN {p} + 4']
col = lines[4].index(f)+1
report.update(seed=seed, source=lines.copy(), expected=[[5,col,13,14],[6,col,11,12]])
(t/"oracle.json").write_text(json.dumps(report["expected"]))


def write():
    file.write_text("\n".join(lines)+"\n")


write()
index(file.name)
for line, column, dest, ret in report["expected"]:
    row = at(file.name, line, column, True)
    assert row["provider"]["position"]["line"] == dest and row["returns"][0]["keyword"]["line"] == ret
    assert row["arguments"][0]["formal"]["line"] == dest
assert not cli("call-relations", "--at", file.name, "4", str(lines[3].index(g)+1))["rows"]
assert at(file.name, 8, len(pad)+4)["execution"] == "not-observed"
def pair():
    rows = [at(file.name, n, col) for n in (5, 6)]
    return [[r["provider"]["position"]["line"], len(r["arguments"]), len(r["returns"]),
             len(r["consumers"])] for r in rows]


original = at(file.name, 5, col)
for change in ("argument", "body", "header", "recipe", "swap"):
    if change == "argument":
        lines[4] = lines[4].replace(u, v)
        write()
    elif change == "body":
        lines[13] = pad + "RETURN " + p
        write()
    elif change == "header":
        header.write_text("#define FACT 7\n")
    elif change == "recipe":
        cli("init", "--file", file.name, "--mode", "3", "--replace")
    else:
        before_swap = pair()
        lines[4], lines[5] = lines[4].replace(f, g), lines[5].replace(g, f)
        write()
    old = original["id"]
    assert cli("call-relations", "--id", old)["state"] == "stale"
    assert cli("update")["summary"]["accepted"] == 1
    rejection = cli("call-relations", "--id", old, error=True)
    original = at(file.name, 5, col)
    assert binding(original["arguments"][0]["expression"])["name"] == v
    assert original["provider"]["position"]["line"] == (11 if change == "swap" else 13)
    if change == "body":
        assert original["returns"][0]["expression"]["expanded"] == p
    report["changes"].append([change, old, original["id"], original["provider"]["name"],
                               original["returns"][0]["expression"]["expanded"], rejection])

assert pair() == before_swap[::-1] and before_swap == [[13,1,1,1],[11,1,1,1]]
report["swap"] = [before_swap, pair()]
report["tamper"] = {}
with sqlite3.connect(next(state.glob("*/index.sqlite"))) as db:
    gen = original["generation"]
    raw, = db.execute("SELECT provenance FROM generation WHERE id=?", (gen,)).fetchone()
    for attack in ("product", "generation", "argument", "session"):
        data = json.loads(raw)
        if attack == "product":
            data["collection"]["products"] = {}
        elif attack == "generation":
            data["collection"]["ticket"] += 1
        elif attack == "session":
            data["collection"]["run"] = a["session"]
        else:
            data["relations"]["edges"][0]["position"] += 1
        db.execute("UPDATE generation SET provenance=? WHERE id=?", (json.dumps(data), gen))
        db.commit()
        report["tamper"][attack] = cli("call-relations", "--id", original["id"], error=True)
        db.execute("UPDATE generation SET provenance=? WHERE id=?", (raw, gen))
        db.commit()
assert original == at(file.name, 5, col)
profile = "chain"
chain = [lines[1], lines[2], f"{pad}LOCAL {x} := {f}( {u} )", f"{pad}? {x} + 20",
         "   RETURN", lines[12], f"{pad}LOCAL {y} := {g}( {p} )", f"{pad}RETURN {y}",
         lines[10], f"{pad}RETURN {q} + 1"]
file.write_text("\n".join(chain)+"\n")
index(file.name)
first, second = [at(file.name, line, col, True) for line in (3, 7)]
assert receiver(first)["name"] == x and receiver(second)["name"] == y
assert first["arguments"][0]["formal"]["id"] == binding(second["arguments"][0]["expression"])["id"]
assert receiver(second)["id"] == binding(first["returns"][0]["expression"])["id"]
assert second["arguments"][0]["formal"]["id"] == binding(second["returns"][0]["operands"][0]["expression"])["id"]
report["unseen"] = dict(source=chain, calls=[r["id"] for r in (first, second)],
                        formal=[r["arguments"][0]["formal"]["id"] for r in (first,second)],
                        receiver=[receiver(r)["id"] for r in (first,second)],
                        returned=[r["returns"][0]["expression"]["id"] for r in (first,second)])
print(json.dumps(report, ensure_ascii=False, indent=2).replace(str(root), "$PROJECT"))
