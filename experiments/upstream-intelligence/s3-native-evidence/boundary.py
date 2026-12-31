"""Run a real installed command, fail on entry into any historical reader."""
from pathlib import Path
import os
import subprocess
import sys

release = Path(sys.argv.pop(1)).resolve()
mode = sys.argv.pop(1)
sys.path.insert(0, str(release))
import cli
import hbmk
import native
import live

def forbidden(*args, **kwargs):
    raise AssertionError('legacy evidence reader reached')

for mod, names in ((hbmk, 'capture_plan native_commands native_replay'),
                   (native, 'read ast cpp elf table link_claim dependencies'),
                   (live, 'verify_pragma_parity')):
    for key in names.split():
        setattr(mod, key, forbidden)

real = subprocess.run

def wrapped(argv, **kw):
    p = real(argv, **kw)
    if Path(argv[0]).name == mode:
        assert p.stdout is not None and p.stderr is not None
        p.stdout = b'hbmk2: Processing: /untrusted.hbc\nhbmk2: Linker command:\ngcc nonsense\n'
        p.stderr = b'Error: not found\n'
        with open(os.environ['PANEL_HITS'], 'a') as f:
            print(mode, file=f)
    return p

subprocess.run = wrapped
sys.exit(cli.main())
