"""Run only the reviewed callback fixture under the inherited isolation recipe."""
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
from time import perf_counter
from uuid import uuid4

product = Path(sys.argv[1])
session = uuid4().hex
artifact = hashlib.sha256(product.read_bytes()).hexdigest()


def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))


command = ["unshare", "-Urn", "bwrap", "--unshare-pid", "--die-with-parent",
           "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/usr/lib64", "/usr/lib64",
           "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
           "--ro-bind", product, "/fixture", "--chdir", "/", "--", "/fixture"]
started = perf_counter()
result = subprocess.run(command, env=dict(PATH=os.defpath, LC_ALL="C", HOME="/", TMPDIR="/"),
                        capture_output=True, stdin=subprocess.DEVNULL, timeout=6, preexec_fn=limits)
assert result.returncode == 0, result.stderr
assert hashlib.sha256(product.read_bytes()).hexdigest() == artifact
markers = [line.strip().split() for line in result.stdout.decode().splitlines() if line.strip()]
assert markers == [["body", "CALLED"], ["body", "BLOCKBODY"], ["result", "30"]], markers
print(json.dumps(dict(session=session, artifact_sha256=artifact, markers=markers,
                      destination_evidence="runtime_fixture_body_markers",
                      elapsed_ms=round((perf_counter() - started) * 1000, 3),
                      stderr_lines=len(re.findall(rb"\n", result.stderr))), indent=2))
