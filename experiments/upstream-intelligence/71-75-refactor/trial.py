"""Disposable, single-writer experiment. No public apply command."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

lab = Path(__file__).resolve().parent
root = lab.parents[2]
sys.path.insert(0, str(lab.parent / "66-70-dispatch"))
from probe import run

reviewed = {"local.prg": "b59ae219df5e3870d471bd593d9ab7fba3b9654066cb956bdb5e84c839d76dd4",
            "static.prg": "0a500e1a6f0ce25f39bd46ce43f5edd9884ce4ec8ff177fc247512d3326772e2"}


def elapsed(start):
    return round(1000 * (perf_counter() - start), 3)


def stable(result):
    return {k: v for k, v in result.items() if k != "composition_ms"}


def render(path, data, plan, current):
    if (stable(plan) != stable(current) or plan["decision"] != "review"
            or plan["next_offset"] is not None or plan["observed"] != len(plan["rows"])
            or path.resolve() != path or path.stat().st_nlink != 1
            or plan["project"] != str(path.parent) or plan["unit"] != path.name
            or plan["files"] != [dict(path=path.name, sha256=sha256(data).hexdigest())]):
        raise ValueError("stale, incomplete or foreign plan")
    result, pos = [], 0
    for row in plan["rows"]:
        a, b = row["start"], row["end"]
        if (not pos <= a < b <= len(data) or data[a:b] != row["before"].encode()
                or data.count(b"\n", 0, a) + 1 != row["line"]
                or a - data.rfind(b"\n", 0, a) != row["column"]
                or row["binding"] != plan["declaration"]["id"]):
            raise ValueError("invalid interval")
        result.extend([data[pos:a], row["after"].encode()])
        pos = b
    return b"".join([*result, data[pos:]])


def relations(ask, plan, after):
    """Compare both generations in the new byte coordinate system."""
    def rows(*args):
        page = ask(*args, "--details", "--limit", "100")
        assert page["state"] == "current" and page["next_offset"] is None
        return page["rows"]

    def point(offset):
        if after:
            return offset
        return offset + sum(len(r["after"]) - (r["end"] - r["start"])
                            for r in plan["rows"] if r["end"] <= offset)

    def site(r):
        path, line, _, start, end = r["site"]
        return Path(path).name, line, point(start), point(end)

    functions = rows("functions")
    ids = {r["id"]: site(r) for r in functions}
    edges = []
    for row in functions + rows("symbols"):
        name = row["name"]
        if not after and row["id"] == plan["declaration"]["id"]:
            name = plan["rows"][0]["after"].upper()
        edges.append((site(row), row["kind"], name, row.get("visibility"), ids.get(row.get("owner"))))
        if row["id"] not in ids:
            for use in rows("references", "--id", row["id"]):
                assert not use["captures"]
                edges.append((site(use), use["access"], ids[use["owner"]], site(row)))
    for call in rows("uses"):
        target = ids[call["target"]] if call["target"] else call["name"]
        edges.append((site(call), call["kind"], ids[call["owner"]], target, call["conclusion"]))
    return sorted(edges)


def execute(path):
    product = path.parent / "program"
    start = perf_counter()
    subprocess.run([root / "bin/linux/gcc/hbmk2", path, "-o" + str(product), "-gtcgi",
                    "-quiet", "-q0", "-w3", "-es2"], check=True, cwd=path.parent)
    build = elapsed(start)
    result = run(product)
    return dict(build_ms=build, **result)


def experiment(area, init, file, line, new, roles):
    folder = area / new
    folder.mkdir(mode=0o700)
    path = folder / file
    assert folder.is_relative_to("/tmp") and folder.resolve() == folder
    assert new in ("nTotal", "DoubleIt", "Dormant")
    original = (lab / "fixtures" / file).read_bytes()
    assert sha256(original).hexdigest() == reviewed[file]
    if file == "local.prg":
        original = original.replace(b"\n", b"\r\n")
    path.write_bytes(original)
    ask, cold = init(folder, new, [file])
    col = "10" if file == "local.prg" else "17"

    def preview(to=new):
        return ask("rename", "--at", file, str(line), col, "--to", to)

    plan = preview()
    assert sorted(r["reason"] for r in plan["rows"]) == sorted(roles), plan
    before = execute(path)
    edges = relations(ask, plan, False)
    edited = render(path, original, plan, preview())
    assert plan["diff"] and edited != original
    if file == "local.prg":
        assert [r["column"] for r in plan["rows"][1:]] == [35, 44], plan["rows"]
        assert b"// nStart" in edited and b'"' + "ação nStart ".encode() + b'"' in edited
        assert edited.count(b"\r\n") == original.count(b"\r\n")
    for mutation in ("page", "path", "overlap", "column", "recipe", "profile"):
        bad = json.loads(json.dumps(plan))
        if mutation == "page":
            bad["rows"].pop()
        elif mutation == "path":
            bad["files"][0]["path"] = "../outside.prg"
        elif mutation == "overlap":
            bad["rows"][1]["start"] = bad["rows"][0]["start"]
        elif mutation == "column":
            bad["rows"][0]["column"] += 1
        else:
            bad[mutation] = "foreign"
        try:
            render(path, original, bad, plan)
        except ValueError:
            continue
        raise AssertionError(mutation)
    for variant in ("overlap", "column"):
        bad = json.loads(json.dumps(plan))
        if variant == "overlap":
            bad["rows"][1] = bad["rows"][0]
        else:
            bad["rows"][-1]["column"] -= 1
        try:
            render(path, original, bad, bad)
        except ValueError:
            continue
        raise AssertionError(variant)
    path.write_bytes(original + b"\n")
    stale = preview()
    assert stale["state"] == "stale" and not stale["rows"]
    try:
        render(path, path.read_bytes(), plan, stale)
    except ValueError:
        pass
    else:
        raise AssertionError("stale")
    path.write_bytes(original)
    ask("update")
    plan = preview()
    for fail in (True, False):
        start = perf_counter()
        changed = render(path, path.read_bytes(), plan, preview())
        assert changed == edited and path.read_bytes() == original
        try:
            path.write_bytes(changed)
            if fail:
                raise InterruptedError("injected")
            update = ask("update", "--details")
            post = preview("nFresh")
            response = elapsed(start)
            assert post["decision"] == "review" and post["declaration"]["name"] == new.upper()
            assert relations(ask, plan, True) == edges
            after = execute(path)
            validated = elapsed(start)
            assert before["stdout"] == after["stdout"] and "42" in after["stdout"]
        except BaseException as exc:
            path.write_bytes(original)
            assert path.read_bytes() == original
            if not fail or not isinstance(exc, InterruptedError):
                raise
            ask("update")
            plan = preview()
    hot = ask("update")
    assert hot["summary"]["reused"] == 1
    samples = []
    for _ in range(6):
        tick = perf_counter()
        again = preview("nFresh")
        samples.append([elapsed(tick), again["composition_ms"]])
        assert stable(again) == stable(post)
    path.write_bytes(b"FUNCTION (\n")
    broken = ask("update", "--details")
    assert broken["summary"]["refused"] == 1 and preview()["decision"] != "review"
    history = ask("symbols", "--snapshot", str(post["snapshot"]))
    assert history["state"] == "historical" and history["rows"]
    return dict(file=file, ids=[p["declaration"]["id"] for p in (plan, post)],
                snapshots=[plan["snapshot"], post["snapshot"]], relations=len(edges),
                rollback_sha256=sha256(original).hexdigest(), sessions=[before, after],
                edit_to_review_ms=response, validated_ms=validated, cold_ms=cold["update_ms"], warm_ms=hot["update_ms"],
                update_ms=update["update_ms"], unit={k:v for k,v in update["units"][0].items()
                if k.endswith("_ms") or k == "stream_bytes"}, process_composition_ms=samples,
                bytes=len(json.dumps(post, ensure_ascii=False, separators=(",", ":")).encode()),
                failure=broken["summary"], diagnostic=broken["units"][0]["diagnostic"].replace(str(folder), "$FIXTURE"), history=history["snapshot"])
