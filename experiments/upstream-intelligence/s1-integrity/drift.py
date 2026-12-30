"""Run the production check on read-only mounts without touching the checkout."""
from pathlib import Path
import shutil, subprocess, sys
d=Path(sys.argv[1])
tool=Path(__file__).resolve().parent.parent/'hbci'
runtime=tool/'hbci_runtime'
trial=d/'runtime-test'
shutil.copytree(runtime,trial)
command=['bwrap','--ro-bind','/','/','--dev','/dev','--proc','/proc','--bind',d,d,
         '--ro-bind',trial,runtime,'--setenv','TMPDIR',d,sys.executable,'-B',tool/'authority_check.py']
# Same path and bytes must work before each independent mutation.
for name,action in [('new.sql','new'),('call-client.prg','change'),('observer.c','remove')]:
    subprocess.run(command,check=True,capture_output=True)
    target=trial/name
    if action=='remove':
        target.unlink()
    else:
        with target.open('a') as file: file.write('-- drift\n')
    r=subprocess.run(command,capture_output=True)
    assert r.returncode and name.encode() in r.stderr,(name,r.stderr)
    print('rejected',action,name)
    if action=='new': target.unlink()
    else: shutil.copy2(runtime/name,target)
