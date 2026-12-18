"""Compare identical rename plans, rotating order. Build time excluded."""
from pathlib import Path
from statistics import median
import tempfile
from time import perf_counter

from routine_preview import ROOT, build, preview


def benchmark(tools):
    modes = [(False, False), (True, False), (False, True), (True, True)]
    samples = {mode: [] for mode in modes}
    expected = None
    for n in range(8):
        offset = n % len(modes)
        for mode in modes[offset:] + modes[:offset]:
            start = perf_counter()
            plan = preview(tools, ROOT / "extras/httpsrv/uhttpd.hbp",
                           "_cookie.prg", "uhttpd_CookieNew", "uhttpd_CreateCookie",
                           incremental=mode[0], compact=mode[1])
            samples[mode].append(round((perf_counter() - start) * 1000))
            assert plan["status"] == "preview"
            if expected is None:
                expected = plan
            assert expected == plan
    for (inc, compact), times in samples.items():
        print("incremental" if inc else "full", "compact" if compact else "all", times, "median ms", median(times))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        tools = Path(temp)
        build(tools)
        benchmark(tools)
