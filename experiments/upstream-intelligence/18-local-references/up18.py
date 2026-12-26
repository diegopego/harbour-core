"""Materializa somente os arquivos modificados do Upstream 17."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
PRIOR = LAB.parent / "17-live-unit"
BASE = "13419d33652dae8986913f7ae25417697c13a536"


def materialize(area):
    if not (area.is_dir() and area.parent == Path("/tmp") and
            re.fullmatch(r"hb-up18\.[A-Za-z0-9]+", area.name)):
        raise ValueError("use a área criada por mktemp -d /tmp/hb-up18.XXXXXXXX")
    env = dict(os.environ, UP18_ROOT=str(ROOT), PYTHONDONTWRITEBYTECODE="1",
               TMPDIR=str(area), TMP=str(area), TEMP=str(area), XDG_CACHE_HOME=str(area / "cache"),
               GIT_OPTIONAL_LOCKS="0")
    subprocess.run(["git", "diff", "--exit-code", BASE, "--", PRIOR], cwd=ROOT, env=env,
                   check=True, stdout=subprocess.DEVNULL)
    delta = LAB / "runtime.patch"
    version = hashlib.sha256(delta.read_bytes()).hexdigest()
    runtime = area / ("runtime-" + version[:16])
    if not runtime.exists():
        with tempfile.TemporaryDirectory(prefix="apply-", dir=area) as scratch:
            tree = Path(scratch) / "runtime"
            tree.mkdir()
            for relative in re.findall(r"^--- a/([\w.]+)$", delta.read_text(), re.M):
                source = PRIOR / relative
                (tree / relative).write_bytes(source.read_bytes())
            subprocess.run(["patch", "--batch", "--fuzz=0", "-p1", "-i", delta],
                           cwd=tree, env=env, check=True, stdout=subprocess.DEVNULL)
            try:
                tree.rename(runtime)
            except OSError:
                if not runtime.is_dir():
                    raise
    return runtime, env


if __name__ == "__main__":
    area = Path(sys.argv[1]).resolve()
    runtime, env = materialize(area)
    os.execve(sys.executable, [sys.executable, "-B", str(runtime / "live.py"), str(area),
                              *sys.argv[2:]], env)
