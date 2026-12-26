"""Run published 18B oracles against the consolidated Marco 19 compiler."""
from pathlib import Path
import sys


import live

sys.path.append(str(Path(__file__).resolve().parent.parent / "18b-intramodule"))
import test_intramodule
import test_live
import test_local


def regression(area, build_data):
    original = test_live.__file__
    try:
        test_live.__file__ = __file__
        report = test_live.scenario(area, "src/rtl/wait.prg", build_data)
    finally:
        test_live.__file__ = original
    test_local.acceptance(area, test_live, build_data, report)
    test_intramodule.acceptance(area, build_data, report)
    report = test_live.scrub(report, area)
    return report, test_live.logical(report["results"], report["profiles"])


if __name__ == "__main__":
    import os

    assert sys.argv[1] == "--interrupt"
    live.import_run(Path(sys.argv[2]), int(sys.argv[3]), before_commit=lambda: os._exit(75))
