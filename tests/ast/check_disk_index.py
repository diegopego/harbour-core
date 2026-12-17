"""Compare persisted results with live PRG queries, including a separate process."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
from statistics import median
from time import perf_counter

from disk_index import ROOT, StaleIndex, build, create, lookup


def check(work, name, target, extra):
    root = work / name
    shutil.copytree(ROOT / "contrib" / name, root, ignore=shutil.ignore_patterns("lib", "obj"))
    modules = [s for s in (root / (name + ".hbp")).read_text().splitlines() if s.endswith(".prg")]
    includes = [ROOT / "contrib" / p for p in extra]
    path = work / (name + ".sqlite")
    start = perf_counter()
    project = create(path, work, root, modules, includes)
    stats = dict(modules=len(modules), bytes=path.stat().st_size, build_ms=round(1000*(perf_counter()-start), 2))
    expected = json.loads(json.dumps(project.find(*target)))
    args = [sys.executable, "-B", Path(__file__).with_name("disk_index.py"), path, root, *modules,
            *["-I" + str(p) for p in includes], "--find", *target]
    start = perf_counter()
    assert json.loads(subprocess.check_output(args)) == expected
    stats["new_process_ms"] = round(1000*(perf_counter()-start), 2)
    times = []
    for _ in range(9):
        start = perf_counter()
        result = lookup(path, root, modules, *target, includes=includes)
        times.append(round(1000*(perf_counter()-start), 3))
        assert result == expected
    stats.update(samples_ms=times, median_ms=median(times), sites=expected["physicalOrigins"])
    for key in project.refs:
        if len(key) > 2:
            try:
                live = project.find(key[0], key[2], key[1])
            except ValueError:
                continue
            assert lookup(path, root, modules, key[0], key[2], key[1], includes) == json.loads(json.dumps(live))
            break
    else:
        raise AssertionError("missing local")

    def stale(files, profiles=((),)):
        try:
            lookup(path, root, files, *target, includes=includes, profiles=profiles)
        except StaleIndex:
            return
        raise AssertionError("stale index accepted")

    stale(modules[:-1])
    stale(modules, [("OTHER",)])
    for file in [target[0], name + ".hbx", name + ".hbp"] + (["tip.ch"] if name == "hbtip" else []):
        p = root / file
        raw, stat = p.read_bytes(), p.stat()
        p.write_bytes(raw.replace(b"TIP_RW  2", b"TIP_RW  3") if file == "tip.ch" else b"!" + raw[1:])
        assert p.read_bytes() != raw
        os.utime(p, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        stale(modules)
        p.write_bytes(raw)
    (root / "hbclass.ch").touch()
    stale(modules)
    return stats


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        build(work)
        print(json.dumps(dict(hbtip=check(work, "hbtip", ("encoder.prg", "tip_GetEncoder"), ["hbssl"]),
                              xhb=check(work, "xhb", ("arrayblk.prg", "hb_ArrayBlock"),
                                        ["hbct", "hbtip", "hbfship", "hbxpp"])), indent=2))
