"""Linux/GCC. Compare incremental snapshots with fresh builds after every mutation."""
import gc
import os
from pathlib import Path
import resource
import shutil
from statistics import median
import tempfile
from time import perf_counter

from index_session import IndexSession
from routine_preview import ROOT, build, discover, scan, ScanCache


def rss():
    gc.collect()
    return int(Path("/proc/self/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE") // 1024


def exercise(tools, tmp):
    src = tmp / "fixture"
    src.mkdir()
    project = src / "scale.hbp"
    names = [f"part{i}.prg" for i in range(12)]
    project.write_text("\n".join(names) + "\n")
    for i, name in enumerate(names):
        (src / name).write_text(f'#include "group{i % 3}.ch"\nFUNCTION Part{i}()\n   RETURN NEXT() + Part{(i + 1) % 12}()\n')
    for i in range(3):
        (src / f"group{i}.ch").write_text(f'#define NEXT Part{i}\n')
    session = IndexSession(tools, project, tmp / "stage")
    def verify():
        start = perf_counter()
        profile, state = session.refresh()
        elapsed = (perf_counter() - start) * 1000
        assert state == scan(tools, session.folder, profile)
        return elapsed

    verify()
    times, memory = [], []
    for i in range(200):
        if i % 5 == 0:
            (src / f"group{i % 3}.ch").write_text(f'#define NEXT Part{(i + 1) % 12}\n')
        else:
            with (src / names[i % 12]).open("a") as stream:
                stream.write(f"// revision {i}\n")
        times.append(verify())
        assert len(session.cache.rebuilt) == (4 if i % 5 == 0 else 1)
        if (i + 1) % 40 == 0:
            memory.append(rss())
            print(i + 1, "refreshes, RSS KiB", memory[-1], flush=True)
    print("200 median ms", round(median(times), 2), "peak KiB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    for clock in ("__TIME__", "__DATE__", "__TIMESTAMP__"):
        (src / names[0]).write_text(f'FUNCTION Part0()\n   RETURN {clock}\n')
        verify()
        verify()
        assert session.cache.rebuilt == names[:1]
    os.environ["INDEX_ENV_PROBE"] = "changed"
    try:
        verify()
        assert session.cache.rebuilt == names
    finally:
        del os.environ["INDEX_ENV_PROBE"]
    print("OK clock and environment")
    # HBX exports stay out of rename plans. Exercise the PRG index only.
    root = tmp / "xhb"
    shutil.copytree(ROOT / "contrib/xhb", root, ignore=shutil.ignore_patterns(".hbmk", "obj", "lib"))
    profile = discover(root / "xhb.hbp")
    cache = ScanCache()
    for i in range(4):
        if i:
            with (root / profile.modules[i]).open("a") as f:
                f.write("// edit\n")
        start = perf_counter()
        actual = scan(tools, root, profile, cache)
        elapsed = (perf_counter() - start) * 1000
        assert actual == scan(tools, root, profile)
        print("XHB", len(profile.modules), "modules, rebuilt", len(cache.rebuilt),
              "ms", round(elapsed, 1), "RSS KiB", rss(), flush=True)


    # Alternate adding/removing a public symbol. Compare every published
    # snapshot with one of the two independently compiled reference states.
    source = root / profile.modules[1]
    base = source.read_bytes()
    variants = [base, base + b"\nFUNCTION IndexStressProbe()\n   RETURN 17\n"]
    references = []
    for variant in variants:
        source.write_bytes(variant)
        references.append(scan(tools, root, profile))
    assert references[0] != references[1]
    samples = []
    for i in range(200):
        variant = (i + 1) % 2
        source.write_bytes(variants[variant])
        start = perf_counter()
        current = scan(tools, root, profile, cache)
        samples.append((perf_counter() - start) * 1000)
        assert cache.rebuilt == [profile.modules[1]] and current == references[variant]
        if (i + 1) % 40 == 0:
            print("XHB revision", i + 1, "RSS KiB", rss(), flush=True)
    print("XHB 200 median ms", round(median(samples), 2))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        build(work)
        exercise(work, work)
