"""Run the reviewed products under the Cycle 7 isolation recipe."""
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
from uuid import uuid4


def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))


observed = []
for name, path, expected in zip(("exact", "checkpoints"), map(Path, sys.argv[1:]),
                                (("22",), ("1 2 2 22", "3:U:U|1:N:U|2:N:N")), strict=True):
    artifact = sha256(path.read_bytes()).hexdigest()
    session = uuid4().hex
    command = ["unshare", "-Urn", "bwrap", "--unshare-pid", "--die-with-parent",
               "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/usr/lib64", "/usr/lib64",
               "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
               "--ro-bind", path, "/fixture", "--chdir", "/", "--", "/fixture"]
    result = subprocess.run(command, env=dict(PATH=os.defpath, LC_ALL="C", HOME="/", TMPDIR="/"),
                            capture_output=True, stdin=subprocess.DEVNULL, timeout=6, preexec_fn=limits)
    assert result.returncode == 0, result.stderr
    assert sha256(path.read_bytes()).hexdigest() == artifact
    lines = tuple(line.strip() for line in result.stdout.decode().splitlines() if line.strip())
    assert lines == expected, (name, lines, result.stderr)
    observed.append(dict(fixture=name, session=session, sha256=artifact, output=lines))
print(json.dumps(observed, indent=2))
