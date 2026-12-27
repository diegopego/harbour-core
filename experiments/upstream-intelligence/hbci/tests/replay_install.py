"""Install a prior HBCI source snapshot without materializing a second checkout."""
from pathlib import Path
import subprocess
import sys

TOOL = Path(__file__).resolve().parents[1]
CORE = TOOL.parents[2]


def materialize(revision, destination):
    selected = [TOOL.relative_to(CORE) / item for item in ("install.py", "hbci_runtime")]
    files = subprocess.check_output(
        ["git", "-C", CORE, "ls-tree", "-r", revision, "-z", "--", *selected])
    for entry in files.split(b"\0"):
        if not entry:
            continue
        metadata, name = entry.decode().split("\t", 1)
        mode, kind, blob = metadata.split()
        assert kind == "blob" and mode in ("100644", "100755"), (mode, kind, name)
        path = destination / (CORE / name).relative_to(TOOL)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(subprocess.check_output(["git", "-C", CORE, "cat-file", "blob", blob]))
        path.chmod(int(mode[-3:], 8))


def main():
    revision, destination, prefix = sys.argv[1:]
    source = Path(destination)
    materialize(revision, source)
    subprocess.run([sys.executable, "-B", source / "install.py", "install", "--prefix", prefix,
                    "--compiler-source", CORE], check=True, timeout=180)


if __name__ == "__main__":
    main()
