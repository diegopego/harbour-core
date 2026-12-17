"""Measure one Python process and compare the xhb index with a fresh rebuild."""
from pathlib import Path
import gc
import json
from time import perf_counter
import resource
from statistics import median
import shutil
import tempfile

from check_incremental import timed
from project_symbols import ROOT, ModuleCache, Project, build


def peak():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)


def measure(work):
    root = work / "xhb"
    shutil.copytree(ROOT / "contrib/xhb", root, ignore=shutil.ignore_patterns("lib", "obj"))
    modules = [s for s in (root / "xhb.hbp").read_text().splitlines() if s.endswith(".prg")]
    includes = tuple(ROOT / "contrib" / p for p in ("hbct", "hbtip", "hbfship", "hbxpp"))
    cache = ModuleCache()

    def index(session=None):
        return Project(work, root, modules, [()], includes, cache=session)

    stats = dict(modules=len(modules), start_peak_mib=peak())
    base, stats["first_ms"] = timed(lambda: index(cache))
    stats["first_peak_mib"] = peak()
    samples, pauses = [], []

    def traced():
        starts = {}
        def trace(phase, info):
            generation = info["generation"]
            if phase == "start":
                starts[generation] = perf_counter()
            elif generation in starts:
                pauses[-1].append((generation, round(1000 * (perf_counter() - starts[generation]), 3)))
        pauses.append([])
        gc.callbacks.append(trace)
        try:
            return timed(lambda: index(cache))
        finally:
            gc.callbacks.remove(trace)


    for _ in range(9):
        same, ms = traced()
        assert not cache.rebuilt and not cache.rebound and same.refs == base.refs
        samples.append(ms)
        del same
    stats.update(unchanged_samples_ms=samples, unchanged_median_ms=median(samples))
    path = root / "arrayblk.prg"
    raw = path.read_bytes()
    assert b"FUNCTION hb_ArrayBlock(" in raw
    path.write_bytes(raw.replace(b"FUNCTION hb_ArrayBlock(", b"FUNCTION DemoArrayBlock("))
    warm, stats["edit_ms"] = traced()
    stats["gc_ms_per_scan_then_edit"] = [round(sum(ms for _, ms in row), 3) for row in pauses]
    stats["oldest_gc_ms_per_scan_then_edit"] = [sum(ms for g, ms in row if g == 2) for row in pauses]
    stats.update(edit_peak_mib=peak(), rebuilt=cache.rebuilt, rebound=cache.rebound)
    assert cache.rebuilt == [((), path.name)]
    assert warm.hrb[(), path.name] != base.hrb[(), path.name]
    cold, stats["fresh_ms"] = timed(index)
    for key in ("refs", "owners", "missing", "names", "sources", "hrb", "data", "public", "exports"):
        assert getattr(warm, key) == getattr(cold, key), key
    return stats


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        build(work)
        print(json.dumps(measure(work), indent=2))
