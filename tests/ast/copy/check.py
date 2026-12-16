"""Characterize the current VM and two XML bindings. No external XML installation."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

here = Path(__file__).resolve().parent
root = here.parents[2]
xhb = root / "contrib/xhb"
xml = root / "contrib/hbmxml"
mini = xml / "3rd/minixml"


def run(name, *options):
    with TemporaryDirectory() as folder:
        exe = Path(folder) / name
        subprocess.run(["hbmk2", here / (name + ".prg"), *options, "-quiet", "-q0",
                        "-gtstd", "-o" + str(exe)], cwd=folder, check=True, timeout=60)
        text = subprocess.check_output([exe], cwd=folder, text=True, timeout=10)
        print(name, text, sep="\n", end="")
        return text.splitlines()


values = run("values", "-w3", "-es2")
assert "source-default=11" in values and "source-new-key=11" in values
assert "overlap={1, 1, 1, 1}" in values
assert run("mxml", xml / "core.c", *sorted(mini.glob("mxml_*.c")),
           "-i" + str(mini), "-warn=low") == ["1", "3"]
# Baseline of the deprecated compatibility library. These are known defects,
# not a contract for future implementations of Clone() or CloneTree().
tree = run("tree", xhb / "txml.prg", xhb / "hbxml.c", "-i" + str(xhb))
assert tree == ["attributes=U", "first/last/", "last/", "generic-parent=root",
                "generic-next=last", "original-id=b"], tree
