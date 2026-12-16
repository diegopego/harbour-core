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

# Original scalar, original child, destination scalar, second destination
# reference to the same child, then case-insensitive lookup for hashes.
for backend in ("-gc0", "-gc3"):
    assert run("identity", backend, "-w3", "-es2") == [
        "assignment array {20, 2, 20, 2}",
        "assignment hash {20, 2, 20, 2, .T.}",
        "copy array {10, 2, 20, 2}",
        "copy hash {10, 2, 20, 2, .F.}",
        "clone array {10, 1, 20, 2}",
        "clone hash {10, 1, 20, 2, .T.}",
    ]
