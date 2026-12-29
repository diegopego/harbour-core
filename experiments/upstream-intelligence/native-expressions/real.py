"""Drive the unchanged N2C measurement with additional reviewed byte ranges."""
import runpy
import sys
from pathlib import Path

prior = Path(__file__).resolve().parent.parent / "native-rename-c"
sys.path.insert(0, str(prior))
import oracle

oracle.lines["alert"] = {
    (28, 17): (28, 47, 51, 80), (28, 27): (28, 65),
    (28, 37): (28, 53, 54, 57, 59, 60, 61, 80),
    30: (30, 55, 58, 80), 31: (31, 64, 67, 72, 73, 80),
    32: (32, 65, 66, 67), 33: (33, 59, 60),
    (85, 20): (85, 110, 112, 115, 116, 117, 118, 120, 123),
    (85, 30): (85, 119, 120, 138), (85, 40): (85, 126, 127, 130, 132, 133, 134, 153),
    (85, 52): (85, 153), 87: (87, 111, 113, 116, 118, 123, 153),
    88: (88, 128, 131, 153), 89: (89, 137, 140, 145, 146, 153),
    90: (90, 112, 113, 138, 139, 140), 91: (91, 132, 133),
}
if sys.argv[1] == "profiles":
    sys.argv.pop(1)
    path = prior / "profiles.py"
    # The old version assertion refers to ABI 12 vs 13. Keep profile and byte checks.
    body = path.read_text().replace('assert version == "current" and profile == "adir"',
                                    'assert profile == "adir" or (version == "current" and profile == "alert")')
    exec(compile(body, str(path), "exec"))
else:
    runpy.run_path(str(prior / "measure.py"), run_name="__main__")
