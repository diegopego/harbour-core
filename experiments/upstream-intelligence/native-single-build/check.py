"""N7 external experiments. Run in a new private directory without network."""
from pathlib import Path
import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
import time

core = Path.cwd()
lab = core / "experiments/upstream-intelligence/native-single-build"
hb = core / "bin/linux/gcc/hbmk2"
d = Path(sys.argv[1])
cli = d / "p/bin/hbci"
client = d / "client"


def report(**fields):
    print(json.dumps(fields), flush=True)


def command(*args, fail=False):
    r = subprocess.run(list(map(str, args)), cwd=d, capture_output=True, timeout=300)
    assert r.returncode == (3 if fail else 0), (args, r.returncode, r.stderr[-1000:], r.stdout[:500])
    return (r.stderr if fail else r.stdout).decode()


def setup(root, descriptor="app.hbp"):
    global app, state, prefix, profile
    app, profile = root, descriptor
    state = d / (app.name + "-state")
    prefix = [cli, "--project", app, "--state-dir", state, "--profile", profile]
    command(*prefix, "init", "--hbp", descriptor, "--hbmk2", hb)
    summary = json.loads(command(*prefix, "index"))["summary"]
    assert not summary["refused"], summary
    report(case=app.name, profile=profile, summary=summary)
    return summary


def receipt(b):
    with sqlite3.connect(next(state.glob("*/index.sqlite"))) as db:
        return db.execute("SELECT * FROM build_evidence WHERE id=?", (b,)).fetchone()


def build(count):
    log = d / (app.name + profile + str(time.monotonic_ns()) + ".exec")
    t = time.monotonic()
    result = json.loads(command("prlimit", "--nofile=1024", "strace", "-f", "-s", 65535, "-e", "execve", "-o", log,
                                *prefix, "build-product", "--all-units"))
    elapsed = round(1000 * (time.monotonic()-t))
    b = result["build"]
    p = json.loads(receipt(b)[4])
    assert len(p["units"]) == count
    calls = [line for line in log.read_text().splitlines() if line.endswith("= 0")]
    link, = [line for line in calls if '/ld"' in line.split(", [")[0]]
    assert sum('/hbmk2"' in line.split(", [")[0] for line in calls) == 1
    assert p["product"]["path"] in link and p["map"] in link
    costs = {}
    for u in p["units"].values():
        obj = Path(u["consumer"]["path"])
        assert str(obj) in link
        costs[obj.name] = [u["control_ms"], obj.stat().st_size, len(json.dumps(u).encode())]
    size = sum(f.stat().st_size for f in Path(p["map"]).parent.rglob("*") if f.is_file())
    report(case=app.name, profile=profile, build=b, elf=p["product"]["sha256"], links=1,
           build_ms=elapsed, bytes=size, units=costs)
    return b


def query(b, *args):
    return json.loads(command(*prefix, "product-provider", "--build", b, *args))


def site(b, file, line, col, symbol, target, definition, column=10):
    args = (file, line, col)
    started = time.monotonic()
    page = query(b, "--at", *args)
    elapsed = round(1000 * (time.monotonic() - started), 1)
    assert (page["schema"], page["version"], page["state"], page["build"]) == (
        "hbci.product-provider", 2, "current", b)
    r, = page["rows"]
    assert r["decision"] == "link-proven" and r["execution"] == "not-observed"
    src = r["provider_source"]
    assert src and src["unit"] == str(app / target), (args, src)
    pos = src["position"]
    assert (pos["file"], pos["line"], pos["column"]) == (str(app / target), definition, column)
    assert query(b, "--id", r["id"]) == page
    for tail in (args, (r["id"],)):
        assert json.loads(command(client, cli, app, state, profile, b, *tail)) == page
    obj = src["consumer"]["path"]
    assert obj == r["product_selection"]["object"]
    assert symbol == r["product_selection"]["symbol"]
    for endpoint in (r, src):
        rel = endpoint["entry"]["relocation"]
        records = command("objdump", "-r", endpoint["consumer"]["path"]).splitlines()
        assert any(line.split() == [format(rel["offset"], "016x"), "R_X86_64_64", symbol]
                   for line in records)
    for path in (obj, page["product"]["path"]):
        assert command("nm", path).count(" T " + symbol + "\n") == 1
    assert "LOAD " + obj in Path(page["map"]).read_text().splitlines()
    report(case=app.name, at=args, symbol=symbol, scope=src["identity"], to=[target, definition, column],
           query_ms=elapsed, bytes=len(json.dumps(page).encode()))
    return r


def body(b, source):
    src = source["provider_source"]
    page = query(b, "--id", src["id"])
    assert page == json.loads(command(client, cli, app, state, profile, b, src["id"]))
    assert page["body"] == src["id"]
    assert all((r["emission_scope"]["id"], r["unit"], r["generation"], r["session"], r["recipe"]) ==
               (src["id"], src["unit"], src["generation"], src["session"], src["recipe"])
               for r in page["rows"])
    return page["rows"]


def original(b):
    a = site(b, "main.prg", 3, 15, "HB_FUN_MYFUNC", "middle.prg", 1)
    z = site(b, "middle.prg", 2, 15, "HB_FUN_MYFUNC1", "leaf.prg", 1)
    assert body(b, a) == [z] and not body(b, z)
    return a, z


command(hb, d / "p/lib/hbci/current/product-client.prg", "-gtstd", "-run-", "-o" + str(client))
base = d / "base"
command("bash", lab.parent / "native-product-provider/case.sh", base, hb)
root = d / "three"
root.mkdir()
for name in ["main.prg", "middle.prg", "leaf.prg", "app.hbp"]:
    shutil.copy(base / name, root)
setup(root)
first = build(3)
a, z = original(first)

# Independent builds of one snapshot. Check the same IDs against both.
second = build(3)
assert second != first
a2, z2 = original(second)
assert a["expression"] == a2["expression"] and a["id"] != a2["id"]
for opaque in (a["id"], a["provider_source"]["id"], z["id"]):
    command(*prefix, "product-provider", "--build", second, "--id", opaque, fail=True)
old = receipt(first)
p = json.loads(old[4])
other = json.loads(receipt(second)[4])
assert p["product"]["sha256"] == other["product"]["sha256"]
at = ("--at", "main.prg", 3, 15)
mid = ("--at", "middle.prg", 2, 15)
positive = [query(first, *pos) for pos in [at, mid]]


def restored():
    assert [query(first, *pos) for pos in [at, mid]] == positive


for path, replacement in [(p["map"], other["map"]), (a["consumer"]["path"], None),
                          (z["consumer"]["path"], a["consumer"]["path"]),
                          (z["provider_source"]["consumer"]["path"], None)]:
    file = Path(path)
    original_bytes = file.read_bytes()
    try:
        if replacement:
            file.write_bytes(Path(replacement).read_bytes())
            assert file.read_bytes() != original_bytes
        else:
            file.unlink()
        for pos in [at, mid]:
            page = query(first, *pos)
            assert page["state"] == "stale" and not page["rows"]
    finally:
        file.write_bytes(original_bytes)
    restored()

with sqlite3.connect(next(state.glob("*/index.sqlite"))) as db:
    left, right = str(a["generation"]), str(z["generation"])
    for field in ["receipt", "generation", "slots", "session"]:
        cut = json.loads(old[4])
        if field == "receipt":
            cut = other
        else:
            cut["units"][left][field] = cut["units"][right][field]
        try:
            db.execute("UPDATE build_evidence SET payload=? WHERE id=?", (json.dumps(cut), first))
            db.commit()
            command(*prefix, "product-provider", "--build", first, *at, fail=True)
        finally:
            db.execute("UPDATE build_evidence SET payload=? WHERE id=?", (old[4], first))
            db.commit()
        restored()

    # Counterfactual producer omissions, separate receipts, never reuse the original ID.
    for which, row in enumerate([a, z]):
        for field in ["selection", "provider-table"]:
            cut = json.loads(old[4])
            if field == "selection":
                slot = cut["units"][str(row["generation"])]["slots"][str(row["selections"][0]["symbol"])]
                slot[field] = None
            else:
                src = row["provider_source"]
                del cut["units"][str(src["generation"])]["slots"][src["symbol_id"]]
            material = [old[1], old[3], old[2], cut, json.loads(old[5])]
            identity = hashlib.sha256(json.dumps(material, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            try:
                db.execute("INSERT INTO build_evidence VALUES(?,?,?,?,?,?)",
                           (identity, *old[1:4], json.dumps(cut), old[5]))
                db.commit()
                rows = [query(identity, *pos)["rows"][0] for pos in [at, mid]]
                assert rows[1-which]["provider_source"] and not rows[which]["provider_source"]
                assert rows[which]["decision"] == ("unknown" if field == "selection" else "link-proven")
                assert rows[which]["candidates"]
            finally:
                db.execute("DELETE FROM build_evidence WHERE id=?", (identity,))
                db.commit()
            restored()
report(case="cuts", stale=4, rejected=4, scoped_ids=3, local=4, restored=12)

# genc.c embeds the source path. Stage distinct directories at the same
# absolute path, in sequence, with separate descriptors and profiles.
root.rename(d / "initial-tree")
root.mkdir()
for name in ["main.prg", "middle.prg", "leaf.prg"]:
    shutil.copy(base / name, root)
(root / "second.hbp").write_text("-q0\n" + (base / "app.hbp").read_text())
setup(root, "second.hbp")
third = build(3)
assert third not in (first, second)
assert json.loads(receipt(third)[4])["product"]["sha256"] == p["product"]["sha256"]
original(third)
command(*prefix, "product-provider", "--build", first, *at, fail=True)
command(*prefix, "product-provider", "--build", third, "--id", a["id"], fail=True)

root.rename(d / "second-tree")
(d / "initial-tree").rename(root)
prefix[-1] = "app.hbp"
restored()

variant = d / "conditional"
variant.mkdir()
for name in ["app.hbp", "main.prg", "leaf.prg"]:
    shutil.copy(base / name, variant)
for name in ["middle.prg", "unused.prg"]:
    shutil.copy(lab / name, variant)
with (variant / "leaf.prg").open("a") as f:
    f.write("FUNCTION Alternate( p )\n   RETURN p\n")
(variant / "route.ch").write_text('#include "switch.ch"\n')
switch = variant / "switch.ch"
switch.write_text("// default\n")
setup(variant)
b = build(3)
head = site(b, "main.prg", 3, 15, "HB_FUN_MYFUNC", "middle.prg", 2)
pair = [site(b, "middle.prg", 7, col, "HB_FUN_MYFUNC1", "leaf.prg", 1) for col in (11, 26)]
assert pair[0]["id"] != pair[1]["id"] and pair[0]["entry"] == pair[1]["entry"]
seen = body(b, head)
assert len(seen) == 3 and all(r in seen for r in pair)
ref, = [r for r in seen if r["kind"] == "function-reference"]
assert ref["first_missing"] == "no-invocation" and not ref["product_selection"]
assert query(b, "--at", "middle.prg", 11, 11)["rows"][0]["owner_id"] != head["provider_source"]["identity"]
assert not query(b, "--at", "unused.prg", 3, 10)["rows"]
switch.write_text("#define CHANGE\n")
assert query(b, *at)["state"] == "stale"
command(*prefix, "update")
changed = build(3)
head2 = site(changed, "main.prg", 3, 15, "HB_FUN_MYFUNC", "middle.prg", 2)
alt = site(changed, "middle.prg", 5, 11, "HB_FUN_ALTERNATE", "leaf.prg", 3)
assert alt in body(changed, head2) and head["consumer"]["sha256"] == head2["consumer"]["sha256"]
assert not query(changed, "--at", "middle.prg", 7, 11)["rows"]
report(case="conditional", siblings=2, reference=1, outside=1, stale=1, alternate=1)

# Held out after freeze. Manually specified call sites, independent of the index.
for name, sources in [
    ("ridge", {"go.prg": "\nFUNCTION Main()\n   RETURN ForkA() + ForkB()\n",
               "deep/end.prg": "\n\nFUNCTION Joined()\n   RETURN 6\n",
               "right.prg": "FUNCTION ForkB()\n\n   RETURN Joined()\n",
               "deep/left.prg": "\nFUNCTION ForkA()\n   RETURN Joined()\n"}),
    ("river", {"src/first.prg": "\n\nFUNCTION Main()\n   RETURN Stone()\n",
               "turn.prg": "FUNCTION Stone()\n   RETURN Reed() + 1\n",
               "src/bend.prg": "\nFUNCTION Reed()\n\n\n   RETURN Stone()\n"})]:
    root = d / name
    for path, text in sources.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text)
    (root / "app.hbp").write_text("\n".join(sources) + "\n")
    setup(root)
    b = build(len(sources))
    if name == "ridge":
        for col, label, file, line in [(11, "HB_FUN_FORKA", "deep/left.prg", 2),
                                       (21, "HB_FUN_FORKB", "right.prg", 1)]:
            head = site(b, "go.prg", 3, col, label, file, line)
            tail = site(b, file, 3, 11, "HB_FUN_JOINED", "deep/end.prg", 3)
            assert body(b, head) == [tail]
    else:
        head = site(b, "src/first.prg", 4, 11, "HB_FUN_STONE", "turn.prg", 1)
        tail = site(b, "turn.prg", 2, 11, "HB_FUN_REED", "src/bend.prg", 2)
        back = site(b, "src/bend.prg", 5, 11, "HB_FUN_STONE", "turn.prg", 1)
        assert body(b, head) == [tail] and body(b, tail) == [back]
        assert back["provider_source"] == head["provider_source"]

# Core HBP with explicitly unsupported allow-multiple-definition.
multi = d / "multifnc"
multi.mkdir()
for f in (core / "tests/multifnc").glob("*"):
    if f.suffix in (".hbp", ".prg"):
        shutil.copy(f, multi)
refusal = setup(multi, "multifnc.hbp")
assert refusal["project_refusal"].endswith("multifnc.hbp:2")
assert refusal["eligible"] == 0 and refusal["excluded"] == 3
command(*prefix, "build-product", "--all-units", fail=True)

collision = d / "collision"
for path, source in [("one/z.prg", "FUNCTION Main()\n   RETURN Zig()\n"),
                     ("two/z.prg", "FUNCTION Zig()\n   RETURN 1\n")]:
    (collision / path).parent.mkdir(parents=True)
    (collision / path).write_text(source)
(collision / "app.hbp").write_text("one/z.prg\ntwo/z.prg\n")
setup(collision)
failure = command(*prefix, "build-product", "--all-units", fail=True)
assert "colisão de C gerado" in json.loads(failure)["reason"]
report(case="collision", reason=json.loads(failure)["reason"])

rtl = d / "rtl"
rtl.mkdir()
for name in ["browse.prg", "browdb.prg", "tbrowse.prg"]:
    path = core / "src/rtl" / name
    shutil.copy(path, rtl)
    assert path.read_bytes() == (rtl / name).read_bytes()
(rtl / "start.prg").write_text("PROCEDURE Main()\n   RETURN\n")
(rtl / "app.hbp").write_text("start.prg\nbrowse.prg\nbrowdb.prg\ntbrowse.prg\n")
setup(rtl)
b = build(4)
head = site(b, "browse.prg", 82, 12, "HB_FUN_TBROWSEDB", "browdb.prg", 47)
tail = site(b, "browdb.prg", 49, 21, "HB_FUN_TBROWSENEW", "tbrowse.prg", 301)
assert tail in body(b, head)
report(case="rtl", complete_edges=2)

# Genuine missing direct physical origin, without mutating a receipt.
macro = d / "expanded"
macro.mkdir()
(macro / "app.hbp").write_text("start.prg\nvia.prg\n")
(macro / "start.prg").write_text("FUNCTION Main()\n   RETURN Temple()\n")
via = macro / "via.prg"
via.write_text("#define LAND Temple\nFUNCTION LAND()\n   RETURN 7\n")
setup(macro)
indirect = build(2)
r, = query(indirect, "--at", "start.prg", 2, 11)["rows"]
assert r["decision"] == "link-proven" and r["product_selection"]["provider"].endswith("/via.o")
assert r["provider_source"] is None and r["first_missing"] == "provider-source"
via.write_text("\nFUNCTION Temple()\n   RETURN 7\n")
assert query(indirect, "--id", r["id"])["state"] == "stale"
command(*prefix, "update")
direct = build(2)
site(direct, "start.prg", 2, 11, "HB_FUN_TEMPLE", "via.prg", 2)
report(case="expanded", partial="provider-source", restored=1)

# New blind positions and owners after the emission-scope fix.
for label, files in [
    ("oak", {"west/run.prg": "FUNCTION Main()\n\n   RETURN Dew() + Sun()\n",
             "sky.prg": "\nFUNCTION Sun()\n   RETURN Lake()\n",
             "west/dew.prg": "FUNCTION Dew()\n   LOCAL cb := {|| Lake() }\n   RETURN Lake()\n",
             "east/lake.prg": "\n\n\nFUNCTION Lake()\n   RETURN 5\n"}),
    ("dune", {"gate.prg": "FUNCTION Main()\n   RETURN Pine()\n",
              "low/tide.prg": "\n\nFUNCTION Tide()\n   RETURN Pine()\n",
              "high/pine.prg": "\nFUNCTION Pine()\n\n   RETURN Tide()\n"})]:
    root = d / label
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text)
    (root / "app.hbp").write_text("\n".join(files) + "\n")
    setup(root)
    b = build(len(files))
    if label == "oak":
        dew = site(b, "west/run.prg", 3, 11, "HB_FUN_DEW", "west/dew.prg", 1)
        sun = site(b, "west/run.prg", 3, 19, "HB_FUN_SUN", "sky.prg", 2)
        direct = site(b, "west/dew.prg", 3, 11, "HB_FUN_LAKE", "east/lake.prg", 4)
        sibling = site(b, "sky.prg", 3, 11, "HB_FUN_LAKE", "east/lake.prg", 4)
        nested = site(b, "west/dew.prg", 2, 20, "HB_FUN_LAKE", "east/lake.prg", 4)
        assert body(b, dew) == [direct] and body(b, sun) == [sibling]
        frame = nested["emission_scope"]
        assert frame["category"] == "BLOCK" and frame["parent"] == dew["provider_source"]["identity"]
        assert frame["identity"] != direct["emission_scope"]["identity"]
        assert query(b, "--id", frame["id"])["rows"] == [nested]
        report(case=label, block=frame["identity"], parent=frame["parent"], creation=nested["owner_id"])
    else:
        pine = site(b, "gate.prg", 2, 11, "HB_FUN_PINE", "high/pine.prg", 2)
        tide = site(b, "high/pine.prg", 4, 11, "HB_FUN_TIDE", "low/tide.prg", 3)
        back = site(b, "low/tide.prg", 4, 11, "HB_FUN_PINE", "high/pine.prg", 2)
        assert body(b, pine) == [tide] and body(b, tide) == [back]
        assert back["provider_source"] == pine["provider_source"]
