"""Real verifier in private read-only views. Always restore control between cases."""
from pathlib import Path
import shutil
import subprocess as sp
import sys

d = Path(sys.argv[1])/'drift'
tool = Path(__file__).resolve().parent.parent/'hbci'
trial = d/'hbci'
shutil.copytree(tool, trial)
cmd = ['bwrap','--ro-bind','/','/','--dev','/dev','--proc','/proc','--bind',d,d,
       '--ro-bind',trial,tool,'--setenv','TMPDIR',d,sys.executable,'-B',tool/'authority_check.py']
for name in ('reader.py','reader.prg','hbci_runtime/guard.py','hbci_runtime/call-client.prg',
             'hbci_runtime/hidden.so','shadow.so','hbci_runtime/observer.c','AUTHORITY.md',
             'authority_check.py','README.md','authority-review.json'):
    sp.run(cmd, check=True, capture_output=True)
    path = trial/name
    original = tool/name
    if name.endswith('.so'):
        sp.run(['git','check-ignore','--quiet',original],check=True)
    if name.endswith('observer.c'):
        path.unlink()
    else:
        with path.open('a') as stream:
            stream.write('\n' if name.endswith('.json') else '\n# drift\n')
    r = sp.run(cmd,capture_output=True)
    needle = name if name != 'AUTHORITY.md' else 'revisão de autoridade'
    assert r.returncode and needle.encode() in r.stderr, (name,r.stderr)
    print('rejected',name)
    if original.exists():
        shutil.copy2(original,path)
    else:
        path.unlink()
sp.run(cmd,check=True,capture_output=True)
