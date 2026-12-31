"""External cases. Never execute a linked subject."""
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time

lab = Path(__file__).resolve().parent
core = lab.parents[2]
hb = core / "bin/linux/gcc/hbmk2"
d = Path(sys.argv[1])
cli = d / "p/bin/hbci"
client = d / "provider-client"


def command(*args, fail=False):
    run = subprocess.run(args, capture_output=True, timeout=120, cwd=d)
    assert (run.returncode == 3 if fail else run.returncode == 0), (args, run.stderr, run.stdout)
    return run.stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


def report(**fields):
    print(json.dumps(fields, ensure_ascii=False), flush=True)


def setup(root, hbp):
    global prefix, project, state, recipe
    project, state, recipe = root, d / (root.name + "-idx"), root / hbp
    prefix = [cli, "--project", project, "--state-dir", state, "--profile", hbp]
    cmd("init", "--hbp", hbp, "--hbmk2", hb, "--harbour-include", core / "include")
    assert cmd("index")["summary"]["refused"] == 0


def cmd(*args):
    return json.loads(command(*prefix, *args))


def build(unit):
    global build_ms
    start = time.monotonic()
    answer = cmd("build-product", "--unit", unit)
    build_ms = round(1000 * (time.monotonic() - start), 1)
    return answer["build"]


def query(b, *args):
    return cmd("product-provider", "--build", b, *args)


def proof(b, unit, line, col, symbol, provider):
    start = time.monotonic()
    page = query(b, "--at", unit, str(line), str(col))
    ms = round(1000 * (time.monotonic() - start), 1)
    assert page["state"] == "current" and page["resolution"] == "observed", page
    row, = page["rows"]
    assert row["decision"] == "link-proven" and not row["installation"] and not row["provider_source"]
    claim = row["product_selection"]
    assert claim["symbol"] == symbol and claim["provider"].endswith("/" + provider), claim
    assert query(b, "--id", row["id"]) == page
    for args in [(unit, str(line), str(col)), (row["id"],)]:
        assert json.loads(command(client, cli, project, state, recipe.name, b, *args)) == page
    # Independent tools on actual ELF and object. Separate link for GNU cross-reference.
    binary = Path(page["product"]["path"])
    assert sha(binary.read_bytes()) == page["product"]["sha256"]
    nm = command("nm", "-S", binary).decode().splitlines()
    hit, = [s.split() for s in nm if s.endswith(" T " + symbol)]
    assert int(hit[0], 16) == claim["address"] and int(hit[1], 16) == claim["definition"]["size"]
    assert symbol in command("objdump", "-r", page["consumer"]["path"]).decode()
    if "archive" in claim:
        assert sha(command("ar", "p", claim["archive"], claim["member"])) == claim["object_sha256"]
    oracle = d / "oracle.map"
    command(hb, recipe, "-quiet", "-run-", "-autohbm-", "-rebuild", f"-L{project}",
            f"-ldflag=-Wl,--cref,-Map,{oracle}", f"-o{d}/oracle")
    cross = oracle.read_text().split("Cross Reference Table")[-1].splitlines()
    matches = [line.split() for line in cross if line.split()[:1] == [symbol]]
    assert len(matches) == 1 and matches[0][1].endswith("/" + provider), matches
    report(case=project.name, at=[unit, line, col], build=b, id=row["id"], recipe=row["recipe"],
           slot=row["entry"]["slot"], offset=row["entry"]["relocation"]["offset"], symbol=symbol,
           provider=provider, address=claim["address"], member_sha256=claim["object_sha256"],
           product=page["product"]["sha256"], build_ms=build_ms, query_ms=ms,
           bytes=len(json.dumps(page, separators=(",", ":")).encode()))
    return page


def cuts(page, second):
    b = page["build"]
    row, = page["rows"]
    args = ("--id", row["id"])
    claim = row["product_selection"]
    for key, path in dict(archive=claim["archive"], member=claim["object"], consumer=page["consumer"]["path"],
                          product=page["product"]["path"], trace=page["trace"], map=page["map"],
                          recipe=recipe).items():
        file = Path(path)
        saved = file.read_bytes()
        try:
            if key in ("member", "consumer"):
                file.unlink()
            elif key == "map":
                other = Path(second["map"]).read_bytes()
                assert other != saved
                file.write_bytes(other)
            else:
                file.write_bytes(saved + b"\n")
            result = query(b, *args)
            assert result["state"] == "stale" and not result["rows"], key
        finally:
            file.write_bytes(saved)
        assert query(b, *args) == page
    with sqlite3.connect(next(state.glob("*/index.sqlite"))) as db:
        old, = db.execute("SELECT payload FROM build_evidence WHERE id=?", (b,)).fetchone()
        for field in ("generation", "slots", "commands"):
            payload = json.loads(old)
            del payload[field]
            db.execute("UPDATE build_evidence SET payload=? WHERE id=?", (json.dumps(payload), b))
            db.commit()
            command(*prefix, "product-provider", "--build", b, *args, fail=True)
            db.execute("UPDATE build_evidence SET payload=? WHERE id=?", (old, b))
            db.commit()
            assert query(b, *args) == page
    report(case=project.name, cuts=10, restored=10)


command(hb, d / "p/lib/hbci/current/product-client.prg", "-gtstd", "-run-", "-o" + str(client))
base = d / "pair"
command("bash", lab / "case.sh", base, hb)
three = d / "three"
three.mkdir()
for name in ("app.hbp", "main.prg", "middle.prg", "leaf.prg"):
    shutil.copy(base / name, three)
setup(three, "app.hbp")
proof(build("main.prg"), "main.prg", 3, 15, "HB_FUN_MYFUNC", "middle.o")
proof(build("middle.prg"), "middle.prg", 2, 15, "HB_FUN_MYFUNC1", "leaf.o")
setup(base, "pair.hbp")
for index in (1, 2):
    b = build("pair.prg")
    pair = [proof(b, "pair.prg", 7, c, "HB_FUN_MYFUNC1", f"libchoice{index}.a(leaf.o)") for c in (11, 26)]
    left, right = [p["rows"][0] for p in pair]
    assert left["entry"] == right["entry"] and left["id"] != right["id"]
    assert len(left["local_archive_offers"]) == 2
    ref, = query(b, "--at", "pair.prg", "6", "18")["rows"]
    assert ref["first_missing"] == "no-invocation" and not ref["product_selection"]
    assert not query(b, "--at", "pair.prg", "2", "16")["rows"]
    assert cmd("registration", "--at", "pair.prg", "2", "16")["counts"] == dict(declaration=1, send=0)
    if index == 1:
        command(*prefix, "product-provider", "--id", left["id"], fail=True)
        (base / "choice.hbc").write_text("libs=choice2 choice1\n")
        assert query(b, "--id", left["id"])["state"] == "stale"
        cmd("update")
        command(*prefix, "product-provider", "--build", b, "--id", left["id"], fail=True)
        previous = left
    else:
        assert previous["product_selection"]["object_sha256"] != left["product_selection"]["object_sha256"]
        command(*prefix, "product-provider", "--build", b, "--id", previous["id"], fail=True)

for place, fn, symbol, pad, libs in [("seixo", "Orvalho", "HB_FUN_ORVALHO", 2, ["sul", "norte"]),
                              ("lagoa", "Casulo", "HB_FUN_CASULO", 5, ["norte", "sul"])]:
    root = d / place
    root.mkdir()
    unit = place + ".prg"
    (root / unit).write_text("\n" * pad + f"FUNCTION Main()\n   RETURN {fn}( 8 )\n")
    (root / "go.hbp").write_text(unit + "\nvia.hbc\n")
    for name, value in [("norte", 14), ("sul", 39)]:
        sub = root / name
        sub.mkdir()
        file = sub / "rio.prg"
        file.write_text(f"FUNCTION {fn}( n )\n   RETURN n + {value}\n")
        command(hb, file, "-quiet", "-run-", "-hblib", f"-o{root}/{name}")
    for iteration in range(2):
        (root / "via.hbc").write_text("libs=" + " ".join(libs) + "\n")
        if iteration:
            assert query(b, "--id", occurrence)["state"] == "stale"
            cmd("update")
        else:
            setup(root, "go.hbp")
        b = build(unit)
        page = proof(b, unit, pad + 2, 11, symbol, f"lib{libs[0]}.a(rio.o)")
        occurrence = page["rows"][0]["id"]
        if not iteration:
            second = query(build(unit), "--id", occurrence)
            cuts(page, second)
        libs.reverse()

rtl = d / "rtl6"
rtl.mkdir()
for unit in ["adir.prg", "alert.prg"]:
    source = core / "src/rtl" / unit
    shutil.copy(source, rtl)
    assert (rtl / unit).read_bytes() == source.read_bytes()
(rtl / "driver.prg").write_text("PROCEDURE Main()\n   RETURN\n")
(rtl / "rtl.hbp").write_text("driver.prg\nalert.prg\nadir.prg\n")
setup(rtl, "rtl.hbp")
proof(build("alert.prg"), "alert.prg", 57, 21, "HB_FUN_HB_COLORINDEX", "libhbrtl.a(colorind.o)")
proof(build("adir.prg"), "adir.prg", 70, 4, "HB_FUN_HB_FNAMESPLIT", "libhbrtl.a(fnsplit.o)")
