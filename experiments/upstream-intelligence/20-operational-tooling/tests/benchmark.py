"""Paired timing and compiler parity for the five slow units."""
import importlib.util
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
from time import perf_counter

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parents[2]
SLOW = ("tbrowse", "tget", "listbox", "tgetlist", "tscalar")
RUN = "0123456789abcdef0123456789abcdef"
sys.path.insert(0, str(LAB / "hbci_runtime"))
from build import build, sha
from live import invoke, recipe
from transport import decode

legacy_build = LAB.parent / "19-project-intelligence" / "build.py"
spec = importlib.util.spec_from_file_location("legacy_build", legacy_build)
before = importlib.util.module_from_spec(spec)
spec.loader.exec_module(before)


def measure(area):
    old = before.build(area / "old")
    current = build(area / "build", ROOT)
    samples = []
    for stem in SLOW:
        source = ROOT / "src/rtl" / (stem + ".prg")
        config = recipe(area, source, [ROOT / "include"], [], 3, installation=area, cwd=area)
        reports, expected, stream = {}, None, None
        for label, binary, observed in (
            ("official", old["binaries"]["reference"]["path"], False),
            ("old_disabled", old["binaries"]["observed"]["path"], False),
            ("new_disabled", current["binaries"]["observed"]["path"], False),
            ("old_enabled", old["binaries"]["observed"]["path"], True),
            ("new_enabled", current["binaries"]["observed"]["path"], True),
        ):
            clocks, validation, reads = [], [], []
            for _ in range(3):
                folder = area / "products"
                wire = area / "stream.tsv"
                process, artifacts, _, elapsed = invoke(config, binary, folder,
                                                        RUN if observed else None, wire)
                outcome = (process.returncode, process.stdout, process.stderr, artifacts)
                if expected is None:
                    expected = outcome
                assert process.returncode == 0 and outcome == expected, (label, stem)
                if observed:
                    started = perf_counter()
                    raw = wire.read_bytes()
                    reads.append(round((perf_counter() - started) * 1000, 3))
                    if stream is None:
                        stream = raw
                    assert stream == raw, (label, stem, sha(stream), sha(raw))
                    started = perf_counter()
                    decode(raw, RUN, config, process.returncode)
                    validation.append(round((perf_counter() - started) * 1000, 3))
                    wire.unlink()
                clocks.append(elapsed)
                for artifact in folder.iterdir():
                    artifact.unlink()
                folder.rmdir()
            reports[label] = dict(compiler_ms=median(clocks))
            if observed:
                reports[label].update(read_ms=median(reads), validation_ms=median(validation))
        samples.append(dict(unit=stem, timings=reports, stream_bytes=len(stream),
                            same_products=True, same_stream=True))
    return dict(cases=samples, old_build_ms=round(old["build_ms"], 3),
                new_build_ms=round(current["build_ms"], 3))


if __name__ == "__main__":
    print(json.dumps(measure(Path(sys.argv[1]).resolve()), indent=2))
