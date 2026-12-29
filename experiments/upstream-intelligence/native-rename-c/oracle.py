"""External byte oracle for the frozen Core revision. Never shipped or passed to HBCI."""
from pathlib import Path
import subprocess

# The first function only in savebuff. Literal byte substitutions on reviewed lines.
lines = {
    "savebuff": {49: (49, 51, 52), 54: (54, 56, 57), 59: (59, 62)},
    "readkey": {51: range(51, 74)},
    "adir": {
        (49, 16): (49, 64, 70, 73, 96), (49, 27): (49, 78, 79, 104),
        (49, 34): (49, 81, 82, 107), (49, 41): (49, 84, 85, 110),
        (49, 48): (49, 87, 88, 113), (49, 55): (49, 90, 91, 96, 116),
        51: (51, 96, 97, 101), 52: (52, 97, 99, 121), 53: range(53, 117),
        (55, 10): (55, 79, 103), (55, 20): (55, 82, 106), (55, 30): (55, 85, 109),
        (55, 40): (55, 88, 112), (55, 50): (55, 91, 115), 57: range(57, 117),
        59: (59, 70, 72), 60: (60, 70, 73), 61: (61, 70, 73)
    }
}


def check(area, unit, original, site, reply):
    stem = Path(unit).stem
    line, col, start, end, _, _, dest = site
    reviewed = lines[stem]
    old = original[start:end]
    chunks = original.splitlines(keepends=True)
    for number in reviewed.get((line, col), reviewed.get(line)):
        chunks[number-1] = chunks[number-1].replace(old, dest.encode())
    scratch = area / "apply"
    target = scratch / unit
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(original)
    subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=scratch,
                   input=reply["diff"].encode(), check=True)
    assert target.read_bytes() == b"".join(chunks), (unit, line, col)
