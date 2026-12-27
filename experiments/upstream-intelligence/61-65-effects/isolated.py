"""Run only reviewed fixture executables with a disposable DB directory."""
from hashlib import sha256
import os
import resource
import subprocess
from uuid import uuid4


def limits():
    for kind, ceiling in ((resource.RLIMIT_CPU, 4), (resource.RLIMIT_FSIZE, 1048576),
                          (resource.RLIMIT_AS, 512 * 1048576)):
        resource.setrlimit(kind, (ceiling, ceiling))


def observe(product, expected):
    digest = sha256(product.read_bytes()).hexdigest()
    command = ["unshare", "-Urn", "bwrap", "--unshare-pid", "--die-with-parent",
               "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/usr/lib64", "/usr/lib64",
               "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
               "--ro-bind", product, "/fixture", "--tmpfs", "/work", "--chdir", "/work",
               "--", "/fixture"]
    result = subprocess.run(command, env=dict(PATH=os.defpath, LC_ALL="C", HOME="/work", TMPDIR="/work"),
                            capture_output=True, stdin=subprocess.DEVNULL, text=True, timeout=8,
                            preexec_fn=limits)
    assert not result.returncode and result.stdout.split() == expected.split(), (
        result.returncode, result.stdout[:500], result.stderr[:500])
    assert sha256(product.read_bytes()).hexdigest() == digest
    return dict(session=uuid4().hex, product=digest, observed=result.stdout.split())
