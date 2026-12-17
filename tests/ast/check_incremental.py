"""Linux/GCC. Compare a warm project index against a fresh one after each change."""
from pathlib import Path
import json
import shutil
import subprocess
import tempfile
from time import perf_counter

from project_symbols import ROOT, ModuleCache, Project, build


def timed(action):
    start = perf_counter()
    result = action()
    return result, round(1000 * (perf_counter() - start), 3)


def exercise(work):
    root = work / "hbtip"
    shutil.copytree(ROOT / "contrib/hbtip", root, ignore=shutil.ignore_patterns("lib", "obj"))
    modules = [s for s in (root / "hbtip.hbp").read_text().splitlines() if s.endswith(".prg")]
    assert len(modules) == 18
    cache = ModuleCache()
    stats = {}

    def index(cache=None):
        return Project(work, root, modules, [()], (ROOT / "contrib/hbssl",), cache=cache)

    def compare(case, expected, previous=None):
        warm, ms = timed(lambda: index(cache))
        cold, full = timed(index)
        for key in ("refs", "owners", "missing", "names", "sources", "hrb", "data", "public", "exports"):
            assert getattr(warm, key) == getattr(cold, key), (case, key)
        rebuilt = [m for _, m in cache.rebuilt]
        assert sorted(rebuilt) == sorted(expected), (case, rebuilt)
        changed = [m for k, m in warm.hrb if previous and warm.hrb[k, m] != previous.hrb[k, m]]
        rebound = [m for _, m in cache.rebound]
        assert sorted(rebound) == sorted(expected + (["mail.prg"] if case == "local" else [])), rebound
        stats[case] = dict(rebound=rebound, ms=ms, fresh_ms=full, rebuilt=rebuilt, changed_hrb=changed)
        return warm

    base = compare("first", modules)
    compare("unchanged", [], base)
    path = root / "tip.ch"
    raw = path.read_bytes()
    path.write_bytes(raw.replace(b"TIP_RW  2", b"TIP_RW  3"))
    header = compare("header", ["ftpcli.prg", "smtpcli.prg"], base)
    assert stats["header"]["changed_hrb"] == ["ftpcli.prg"]
    path.write_bytes(raw)
    compare("restore", ["ftpcli.prg", "smtpcli.prg"], header)
    target = ("encoder.prg", "tip_GetEncoder")
    refs, search = timed(lambda: base.find(*target))
    edits, preview = timed(lambda: base.preview(*target, "tip_ResolveEncoder"))
    assert set(edits) == {"encoder.prg", "mail.prg"}
    stats["preview"] = dict(find_ms=search, verified_ms=preview, sites=refs["physicalOrigins"])
    assert refs["exports"] == [{"file": "hbtip.hbx", "line": 59}]
    stats["preview"]["regenerate"] = refs["exports"]
    # Change only the definition file. Cached callers must lose their old binding.
    (root / "encoder.prg").write_bytes(edits["encoder.prg"])
    partial = compare("local", ["encoder.prg"], base)
    assert not any(r["module"] == "mail.prg" for r in partial.find(
        "encoder.prg", "tip_ResolveEncoder")["references"])
    (root / "mail.prg").write_bytes(edits["mail.prg"])
    final = compare("caller", ["mail.prg"], partial)
    assert final.find("encoder.prg", "tip_ResolveEncoder")["physicalOrigins"] == refs["physicalOrigins"]
    subprocess.run([ROOT / "bin/linux/gcc/hbmk2", "-hblib", "-o" + str(work / "hbtip_lib"),
                    "-hbx=hbtip.hbx", "-i" + str(ROOT / "contrib/hbssl"), *modules,
                    *sorted(p.name for p in root.glob("*.c")), "-quiet", "-q0"],
                   cwd=root, check=True, timeout=90)
    regenerated = compare("exports", [], final)
    removed = set(base.exports) - set(regenerated.exports)
    added = set(regenerated.exports) - set(base.exports)
    assert removed == {"TIP_GETENCODER"} and added == {"TIP_RESOLVEENCODER"}, (removed, added)
    stats["exports"].update(removed=sorted(removed), added=sorted(added))
    assert regenerated.find("encoder.prg", "tip_ResolveEncoder")["exports"]
    return stats


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        build(work)
        print(json.dumps(exercise(work), indent=2))
