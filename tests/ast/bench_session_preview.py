"""Exclusive timings for warm HTTP previews. Only write to a disposable copy."""
from collections import Counter
from pathlib import Path
import shutil
from statistics import median
import tempfile
from time import perf_counter
from unittest.mock import patch

import index_session as reader
import rename_transaction as tx
import routine_preview as rp


def measure(session, request):
    times = Counter()
    phase = "refresh"
    last = perf_counter()

    def switch(label):
        nonlocal last, phase
        now = perf_counter()
        times[phase] += (now - last) * 1000
        phase, last = label, now

    def timed(fn, label, resume=None):
        def wrapper(*args, **kwargs):
            previous = phase
            switch(label)
            result = fn(*args, **kwargs)
            switch(resume or previous)
            return result
        return wrapper

    def run(*args, **kwargs):
        name = Path(args[0]).name
        return timed(original, name)(*args, **kwargs)

    original = rp.run
    with patch.object(reader, "prepare", timed(reader.prepare, "copy and paths")), \
         patch.object(rp, "discover", timed(rp.discover, "profile")), \
         patch.object(reader, "scan", timed(reader.scan, "initial scan")), \
         patch.object(reader, "plan_copy", timed(reader.plan_copy, "plan and edit")), \
         patch.object(rp, "scan", timed(rp.scan, "trial scan", "compare")), \
         patch.object(rp, "read_stream", timed(rp.read_stream, "read and split")), \
         patch.object(rp, "decode_stream", timed(rp.decode_stream, "decode JSON")), \
         patch.object(rp, "select_records", timed(rp.select_records, "select records")), \
         patch.object(rp, "project_unit", timed(rp.project_unit, "collect facts")), \
         patch.object(rp, "run", run):
        start = last = perf_counter()
        response = session.request(request)
        switch("done")
        times["total"] = (last - start) * 1000
    assert not response["rebuilt"]
    return response["plan"], times


def benchmark(tools, work):
    folder = work / "http"
    shutil.copytree(rp.ROOT / "extras/httpsrv", folder, ignore=shutil.ignore_patterns(".hbmk"))
    project = folder / "uhttpd.hbp"
    args = "_cookie.prg", "uhttpd_CookieNew", "uhttpd_CreateCookie"
    request = dict(op="preview", module=args[0], old=args[1], new=args[2])
    before = tx.manifest(folder)
    expected = rp.preview(tools, project, *args, incremental=False, compact=False)
    assert expected["status"] == "preview"
    session = reader.IndexSession(tools, project, work / "scratch")
    session.refresh()
    samples = []
    for _ in range(12):
        plan, times = measure(session, request)
        assert plan == expected
        samples.append(times)
    assert tx.manifest(folder) == before
    for stage in samples[0]:
        print(stage, len(samples), "median ms", round(median(s[stage] for s in samples), 3))

    # The write API repeats validation. Time the complete operation separately.
    revision = tx.validate(tools, project, *args)[0]["revision"]
    apply, undo = [], []
    for _ in range(6):
        start = perf_counter()
        tx.execute(tools, project, revision, *args)
        apply.append((perf_counter() - start) * 1000)
        start = perf_counter()
        tx.execute(None, project, revision, undo=True)
        undo.append((perf_counter() - start) * 1000)
        assert tx.manifest(folder) == before
    print("apply with validation", len(apply), "median ms", round(median(apply), 3))
    print("undo", len(undo), "median ms", round(median(undo), 3))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        rp.build(work)
        benchmark(work, work)
