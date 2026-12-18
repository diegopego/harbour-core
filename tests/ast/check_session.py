"""Session isolation and warm query timings. Run after the Linux/GCC build."""
import json
from pathlib import Path
from statistics import median
import tempfile
from time import perf_counter

from index_session import IndexSession
from routine_preview import ROOT, build, preview, scan


def isolation(tools, work):
    root = work / "source"
    root.mkdir()
    project = root / "demo.hbp"
    modules = ["a.prg", "b.prg", "service.prg"]
    base = "\n".join(modules) + "\n"
    project.write_text(base)
    a = root / "a.prg"
    a.write_text('#define PRIVATE_RULE\n#include "route.ch"\nFUNCTION DemoA()\nRETURN ROUTE()\n')
    b = root / "b.prg"
    b.write_text('#include "route.ch"\nFUNCTION DemoB()\nRETURN ROUTE()\n')
    routes = root / "route.ch"
    routes.write_text('#ifdef PRIVATE_RULE\n#define ROUTE AlphaTarget\n#else\n'
                      '#include "second.ch"\n#endif\n')
    second = root / "second.ch"
    second.write_text('#define ROUTE BetaTarget\n')
    service = root / "service.prg"
    service.write_text('FUNCTION AlphaTarget()\nRETURN 1\nFUNCTION BetaTarget()\nRETURN 2\n')
    session = IndexSession(tools, project, work / "session")

    def verify(rebuilt, targets):
        profile, actual = session.refresh()
        assert session.cache.rebuilt == rebuilt, session.cache.rebuilt
        assert actual == scan(tools, session.folder, profile)
        assert [name for _, _, role, name, _, _ in actual[0] if role == "call"] == targets
        return session.generation

    def find(generation):
        return session.request(dict(op="find", generation=generation, name="AlphaTarget"))["rows"]

    def rejected(fn):
        try:
            fn()
        except ValueError:
            return
        raise AssertionError("request should fail")

    ab = ["ALPHATARGET", "BETATARGET"]
    aa = ["ALPHATARGET"] * 2
    first = verify(modules, ab)
    assert len(find(first)) == 2
    verify([], ab)
    rejected(lambda: find(first))
    second.write_text('#define ROUTE AlphaTarget\n')
    verify(["b.prg"], aa)
    project.write_text(base + "-DPRIVATE_RULE\n")
    verify(modules, aa)
    second.write_text('#define ROUTE BetaTarget\n')
    verify([], aa)
    project.write_text(base)
    last = verify(modules, ab)
    saved = session.cache
    original = service.read_bytes()
    a.write_bytes(a.read_bytes() + b"// input changed before later error\n")
    service.write_bytes(original + b"#error failed refresh\n")
    rejected(session.refresh)
    assert session.cache is saved and session.generation == last and not session.ready
    rejected(lambda: find(last))
    service.write_bytes(original)
    verify(["a.prg"], ab)
    response = session.request(dict(op="preview", module="service.prg", old="AlphaTarget", new="NextTarget"))
    assert response["plan"] == preview(tools, project, "service.prg", "AlphaTarget", "NextTarget",
                                      incremental=False, compact=False)
    assert response["plan"]["status"] == "preview" and not response["rebuilt"]
    assert len(find(response["generation"])) == 2 and service.read_bytes() == original
    verify([], ab)
    print("OK isolated PP rules, active CH, profile changes, failed refresh, generations and trial edits")


def measure(tools, work):
    project = ROOT / "extras/httpsrv/uhttpd.hbp"
    session = IndexSession(tools, project, work / "http")
    cold = perf_counter()
    result = session.request(dict(op="refresh"))
    print("HTTP initial refresh ms", round((perf_counter() - cold) * 1000, 2))
    expected = preview(tools, project, "_cookie.prg", "uhttpd_CookieNew", "uhttpd_CreateCookie",
                       incremental=False, compact=False)
    for op, count in (("find", 1000), ("refresh", 6), ("preview", 6)):
        samples = []
        for _ in range(count):
            req = dict(op=op, generation=result["generation"], name="uhttpd_CookieNew",
                       module="_cookie.prg", old="uhttpd_CookieNew", new="uhttpd_CreateCookie")
            start = perf_counter()
            result = session.request(req)
            json.dumps(result)
            samples.append((perf_counter() - start) * 1000)
            assert not result.get("rebuilt")
            if op == "find":
                assert len(result["rows"]) == 2
            if op == "preview":
                assert result["plan"] == expected
        print(op, count, "median ms", round(median(samples), 4))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        tools = Path(tmp)
        build(tools)
        isolation(tools, tools)
        measure(tools, tools)
