"""Drive the public JSONL client and check independently rebuilt snapshots."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import query

HERE = Path(__file__).resolve().parent


def find(raw, needle, inside=None):
    data = needle.encode()
    start = raw.index(data, raw.index(inside.encode()) if inside else 0)
    return dict(start=start, end=start + len(data), expected=needle)


def point(raw, file, needle, inside=None):
    start = find(raw, needle, inside)["start"]
    return dict(file=file, line=1 + raw.count(b"\n", 0, start),
                byteColumn=start - raw.rfind(b"\n", 0, start))


def edit(raw, file, needle, text, inside=None):
    return dict(file=file, text=text, **find(raw, needle, inside))


@contextmanager
def client(work, variant="B", *, metrics=None):
    proc = subprocess.Popen([sys.executable, "-B", HERE / "query.py", "--stdio",
                             "--work", work, "--variant", variant],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    transcript = []

    def memory(stage):
        if metrics is not None:
            fields = Path(f"/proc/{proc.pid}/status").read_text().splitlines()
            metrics[stage] = {row.split(":")[0]: int(row.split()[1])
                              for row in fields if row.startswith(("VmRSS:", "VmHWM:"))}

    def ask(op=None, *, invalid=None, ok=True, **fields):
        request = dict(id=len(transcript) + 1, op=op, **fields)
        sent = json.dumps(request).encode() if invalid is None else invalid
        proc.stdin.write(sent + b"\n")
        proc.stdin.flush()
        received = proc.stdout.readline()
        assert received, sent
        result = json.loads(received)
        assert result["id"] == (request["id"] if invalid is None else None), (sent, result)
        assert result["ok"] == ok, (sent, result)
        transcript.append(dict(request=request if invalid is None else sent.decode(), response=result))
        memory(str(len(transcript)))
        return result

    try:
        yield ask, transcript
    finally:
        proc.stdin.close()
        proc.stdout.close()
        assert proc.wait(timeout=20) == 0


def dest(row):
    target = row.get("target")
    return (target["module"], target["scope"], target["name"]) if target else None


def calls(answer):
    return [row for row in answer["occurrences"] if row["role"] == "call"]


def shape(rows):
    """Strip version-local numbering before comparing independent sessions."""
    def remove_version(value):
        if isinstance(value, dict):
            return {k: remove_version(v) for k, v in value.items() if k not in ("snapshot", "occurrence")}
        if isinstance(value, list):
            return [remove_version(item) for item in value]
        return value

    return remove_version(rows)


def fixture(project, file):
    return (HERE / "cases" / project / file).read_bytes()


def snapshot_state(snapshot):
    return (shape([snapshot.inspected(row) for row in snapshot.rows]),
            {module: unit.hrb for module, unit in snapshot.units.items()},
            {module: unit.diagnostics for module, unit in snapshot.units.items()})


def check_clean(work, variant, project, changes, expected_rebuilt, profile="default"):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        session = query.Session(work, root, variant)
        cold = query.Session(work, root, variant, cold=True)
        args = dict(id=1, op="open", project=project, profile=profile)
        original = session.request(args)["snapshot"]
        original_cold = cold.request(args)["snapshot"]
        overlay = dict(id=2, op="update", changes=changes)
        result = session.request(dict(overlay, snapshot=original))
        clean = cold.request(dict(overlay, snapshot=original_cold))
        assert result["rebuilt"] == expected_rebuilt, result
        assert snapshot_state(session.snapshots[result["snapshot"]]) == snapshot_state(cold.snapshots[clean["snapshot"]])
        return result


def exercise(work, variant, keep):
    app = fixture("demo", "app.prg")
    leaf = fixture("demo", "leaf.ch")
    demo = "cases/demo/demo.hbp"
    folded = point(app, "app.prg", "Worker", "RETURN IIF")
    shared = point(leaf, "leaf.ch", "Worker")
    tw = point(app, "app.prg", "Worker", "TWICE")
    name = dict(file="service.prg", name="Worker")
    with client(work, variant) as (ask, transcript):
        base = ask("open", project=demo)["snapshot"]
        original = calls(ask("resolve", snapshot=base, **folded))
        assert len(original) == 1 and original[0]["resolution"] == "candidate", original
        assert original[0]["emission"] == "unknown"
        assert ("callToken" in original[0]["evidence"]) == (variant == "C"), original
        hits = calls(ask("resolve", snapshot=base, **tw))
        assert len(hits) == 2 and len({r["occurrence"] for r in hits}) == 2
        assert all(dest(row) == ("service.prg", "public", "WORKER") for row in hits)
        local = calls(ask("resolve", snapshot=base, **shared))
        assert {dest(r) for r in local} == {("service.prg", "public", "WORKER"), ("other.prg", "static", "WORKER")}
        first = ask("references", snapshot=base, limit=2, detail=True, **name)
        assert (first["totalKnown"], first["physicalIntervals"], first["truncated"]) == (4, 3, True)
        second = ask("references", snapshot=base, cursor=first["nextCursor"], limit=2, **name)
        assert not second["truncated"] and len(second["occurrences"]) == 2
        assert {r["occurrence"] for r in first["occurrences"]}.isdisjoint(r["occurrence"] for r in second["occurrences"])
        app_change = [edit(app, "app.prg", "Worker", "Spare", "TWICE")]
        invalid = dict(app_change[0], expected="Nobody")
        assert ask("update", snapshot=base, changes=[invalid], ok=False)["error"]["code"] == "expected_bytes"
        changed = ask("update", snapshot=base, changes=app_change)
        assert changed["rebuilt"] == ["app.prg"]
        child = changed["snapshot"]
        assert {dest(r) for r in calls(ask("resolve", snapshot=child, **tw))} == {("service.prg", "public", "SPARE")}
        assert {dest(r) for r in calls(ask("resolve", snapshot=base, **tw))} == {("service.prg", "public", "WORKER")}
        assert ask("references", snapshot=child, declaration=first["declaration"], ok=False)["error"]["code"] == "snapshot_mismatch"
        assert ask("references", snapshot=child, cursor=first["nextCursor"], ok=False, **name)["error"]["code"] == "cursor"
        assert ask("update", snapshot=base, changes=app_change * 2, ok=False)["error"]["code"] == "overlap"
        ask("release", snapshot=child)
        assert ask("diagnostics", snapshot=child, ok=False)["error"]["code"] == "unknown_snapshot"
        ask("resolve", invalid=b"{", ok=False)
        ask("resolve", invalid=b'{"id":1e999}', ok=False)
        assert ask("update", snapshot=base, changes=[dict(app_change[0], file="../app.prg")],
                   ok=False)["error"]["code"] == "path"
        ask("diagnostics", snapshot=base)
        if keep:
            keep.write_text("".join(json.dumps(row) + "\n" for row in transcript))

        # E10 compares the binding at the new position to the new declaration.
        insertion = dict(file="app.prg", start=0, end=0, expected="",
                         text="PROCEDURE Independent()\n   LOCAL x := 0\n   RETURN\n\n")
        shifted = ask("update", snapshot=base, changes=[insertion])["snapshot"]
        old_n = point(app, "app.prg", "n + 1")
        new_n = point(insertion["text"].encode() + app, "app.prg", "n + 1")
        for version, coord in ((base, old_n), (shifted, new_n)):
            capture, = ask("resolve", snapshot=version, **coord)["occurrences"]
            assert capture["role"] == "capture" and capture["slot"] == -1
            assert capture["target"]["name"] == "N" and capture["target"]["snapshot"] == version
        ask("release", snapshot=shifted)

        # Novo 4 and its reversal. The base continues to describe two different owners.
        changed = ask("update", snapshot=base, changes=[edit(leaf, "leaf.ch", "Worker", "Spare")])
        assert changed["rebuilt"] == ["app.prg", "other.prg"]
        both = calls(ask("resolve", snapshot=changed["snapshot"], **shared))
        assert len(both) == 2 and {dest(r) for r in both} == {("service.prg", "public", "SPARE")}
        undo = ask("update", snapshot=changed["snapshot"],
                   changes=[edit(leaf.replace(b"Worker", b"Spare"), "leaf.ch", "Spare", "Worker")])
        assert shape(calls(ask("resolve", snapshot=undo["snapshot"], **shared))) == shape(local)
        assert ask("diagnostics", snapshot=undo["snapshot"])["hrb"] == ask("diagnostics", snapshot=base)["hrb"]
        for version in (base, changed["snapshot"], undo["snapshot"]):
            ask("release", snapshot=version)

        # E11, same physical interval under a different profile.
        path = "cases/profile/variant.hbp"
        axis = point(fixture("profile", "profile.ch"), "profile.ch", "Worker")
        prof_a = ask("open", project=path, profile="default")["snapshot"]
        prof_b = ask("open", project=path, profile="own-worker")["snapshot"]
        assert ask("open", project=path, profile="missing", ok=False)["error"]["code"] == "profile"
        assert ask("open", project="cases/missing.hbp", ok=False)["error"]["code"] == "missing_project"
        for version, target in ((prof_a, ("service.prg", "public", "WORKER")),
                                (prof_b, ("variant.prg", "static", "WORKER")),
                                (prof_a, ("service.prg", "public", "WORKER"))):
            row, = calls(ask("resolve", snapshot=version, **axis))
            assert dest(row) == target, row
        ask("release", snapshot=prof_a)
        ask("release", snapshot=prof_b)

        # E5 with intact service.prg. The candidate never borrows the old broken unit.
        path = "cases/edit/edit.hbp"
        initial = ask("open", project=path)["snapshot"]
        raw = fixture("edit", "edit.prg")
        bad = ask("update", snapshot=initial,
                  changes=[edit(raw, "edit.prg", 'OutStd( "draft" )', 'OutStd( "draft"')])
        assert not bad["valid"] and bad["rebuilt"] == ["edit.prg"]
        diag = ask("diagnostics", snapshot=bad["snapshot"])
        assert diag["failedModules"] == ["edit.prg"] and any("E00" in d["text"] for d in diag["diagnostics"]), diag
        assert ask("diagnostics", snapshot=initial)["valid"]
        assert ask("references", snapshot=bad["snapshot"], **name)["valid"] is False
        assert ask("references", snapshot=bad["snapshot"], file="edit.prg", name="Editing",
                   ok=False)["error"]["code"] == "unknown_declaration"
        repaired = ask("update", snapshot=bad["snapshot"],
                       changes=[edit(raw, "edit.prg", 'OutStd( "draft"', 'OutStd( "fixed" )')])
        assert repaired["valid"] and repaired["rebuilt"] == ["edit.prg"]
        confirmed = ask("update", snapshot=initial, changes=[edit(raw, "edit.prg", "draft", "fixed")])
        assert ask("diagnostics", snapshot=repaired["snapshot"])["hrb"] == ask(
            "diagnostics", snapshot=confirmed["snapshot"])["hrb"]
        assert shape(ask("references", snapshot=repaired["snapshot"], **name)["occurrences"]) == shape(
            ask("references", snapshot=confirmed["snapshot"], **name)["occurrences"])
        for version in (initial, bad["snapshot"], repaired["snapshot"], confirmed["snapshot"]):
            ask("release", snapshot=version)

        # Novo 1–3 and negative controls (including variable in a different namespace).
        raw = fixture("new", "local.prg")
        new = ask("open", project="cases/new/new.hbp")["snapshot"]
        for marker in ('"Worker()', "// Worker", "#ifdef ABSENT"):
            assert not calls(ask("resolve", snapshot=new, **point(raw, "local.prg", "Worker", marker)))
        use, = ask("resolve", snapshot=new, **point(raw, "local.prg", "Worker", "OutStd( Worker )"))["occurrences"]
        assert use["target"]["role"] == "variable-declaration"
        eliminated, = calls(ask("resolve", snapshot=new, **point(raw, "local.prg", "Worker", '"folded"')))
        assert eliminated["resolution"] == "candidate" and eliminated["candidates"][0]["scope"] == "static"
        surviving, = calls(ask("resolve", snapshot=new, **point(raw, "local.prg", "Worker", "OutStd( Worker()")))
        assert dest(surviving) == ("local.prg", "static", "WORKER")
        discarded, = calls(ask("resolve", snapshot=new, **point(raw, "local.prg", "Worker", "{||")))
        assert discarded["emission"] == "unknown" and discarded["resolution"] == "candidate"
        capture, = ask("resolve", snapshot=new, **point(raw, "local.prg", "n }", "{||"))["occurrences"]
        assert capture["emission"] == "unknown" and capture["resolution"] == "unknown", capture
        combined, = calls(ask("resolve", snapshot=new, **point(raw, "local.prg", "Work,", "JOINCALL")))
        assert [p["text"] for p in combined["fragments"]] == ["WORK", "ER"], combined
        if variant == "B":
            assert combined["resolution"] == "candidate" and combined["emission"] == "unknown"
        else:
            assert dest(combined) == ("local.prg", "static", "WORKER"), combined
            assert combined["emission"] == "native-use"
        dead_join, = calls(ask("resolve", snapshot=new, **point(raw, "local.prg", "Work,", "JOINFN")))
        assert dead_join["resolution"] == "candidate" and dead_join["emission"] == "unknown"
        assert dead_join["fragments"][0]["source"] != combined["fragments"][0]["source"]
        ask("release", snapshot=new)

        # Reserved byte-boundary and same-name lexical declarations.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for source in (HERE / "cases/reserved").iterdir():
                (root / source.name).write_bytes(source.read_bytes().replace(b"\n", b"\r\n"))
            data = (root / "bytes.prg").read_bytes()
            origin_digest = hashlib.sha256(data).digest()
            other = ask("open", root=temp, project="bytes.hbp")["snapshot"]
            site = point(data, "bytes.prg", "Worker")
            assert site["byteColumn"] == data.split(b"\r\n")[1].decode().index("Worker") + 3
            result, = calls(ask("resolve", snapshot=other, **site))
            assert result["source"]["start"] == data.index(b"Worker")
            byte = data.index("ç".encode()) + 1
            err = ask("update", snapshot=other, changes=[dict(file="bytes.prg", start=byte, end=byte,
                                                             expected="", text="")], ok=False)
            assert err["error"]["code"] == "encoding_boundary"
            version = ask("open", root=temp, project="scope.hbp")["snapshot"]
            ambiguous = ask("references", snapshot=version, file="scope.prg", name="N", ok=False)
            assert ambiguous["error"]["code"] == "ambiguous_declaration"
            assert len(ambiguous["error"]["candidates"]) == 2
            for anchor in ambiguous["error"]["candidates"]:
                assert ask("references", snapshot=version, declaration=anchor)["totalKnown"] == 2
            assert hashlib.sha256((root / "bytes.prg").read_bytes()).digest() == origin_digest
            ask("release", snapshot=other)
            active = [version]
            for _ in range(query.MAX_SNAPSHOTS - len(active)):
                active.append(ask("open", root=temp, project="scope.hbp")["snapshot"])
            assert ask("open", root=temp, project="scope.hbp", ok=False)["error"]["code"] == "retention"
            for held in active:
                ask("release", snapshot=held)

    check_clean(work, variant, demo, app_change, ["app.prg"])
    check_clean(work, variant, demo, [edit(leaf, "leaf.ch", "Worker", "Spare")], ["app.prg", "other.prg"])
    check_clean(work, variant, "cases/edit/edit.hbp",
                [edit(fixture("edit", "edit.prg"), "edit.prg", "draft", "fixed")], ["edit.prg"])
    real = work / "tree/tests/ast/hooks/indexing"
    with tempfile.TemporaryDirectory() as temp:
        shutil.copytree(real, Path(temp) / "project")
        folder = Path(temp) / "project"
        # Use the real HBP and both sources; adding a comment leaves the profile intact.
        text = (folder / "use.prg").read_bytes()
        session = query.Session(work, Path(temp) / "snapshots", variant)
        clean = query.Session(work, Path(temp) / "snapshots", variant, cold=True)
        states = []
        for engine in (session, clean):
            original = engine.request(dict(id=1, op="open", root=str(folder), project="index.hbp"))
            assert original["valid"], engine.snapshots[original["snapshot"]].units
            child = engine.request(dict(id=2, op="update", snapshot=original["snapshot"], changes=[
                dict(file="use.prg", start=len(text), end=len(text), expected="", text="// revision\n")]))
            assert child["valid"]
            states.append(snapshot_state(engine.snapshots[child["snapshot"]]))
        assert states[0] == states[1]
        assert child["rebuilt"] == ["use.prg", "text.prg"]
    print(f"{variant}: snapshots, corpus, fronteiras JSONL e paridade com análise limpa OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--variant", choices=("B", "C"), default="B")
    parser.add_argument("--keep", type=Path)
    args = parser.parse_args()
    exercise(query.configure(args.work), args.variant, args.keep)
