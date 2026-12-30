"""External verifier is executed from the source, even with damaged consumers."""
import json, subprocess as sp, sys
from pathlib import Path
d = Path(sys.argv[1])
h = Path(__file__).resolve().parent.parent/'hbci'
p = d/'current'
bundle = d/'bundle-s1'

def invoke(*args, ok=True):
    r=sp.run(args,capture_output=True)
    assert (r.returncode==0)==ok,(args,r.stderr)
    return json.loads(r.stdout if ok else r.stderr)

def install(action,prefix,*args,ok=True):
    return invoke(sys.executable,h/'install.py',action,'--prefix',prefix,*args,ok=ok)

def verify(prefix,receipt):
    args=['--reference',receipt]
    doctor=[prefix/'bin/hbci','--project',h,'--state-dir',d/'check','doctor']
    assert invoke(*doctor)['installation']=='partial'
    assert invoke(*doctor,*args)['installation']=='verified'
    assert install('verify',prefix,ok=False)['error']
    print(install('verify',prefix,*args))
    for name in ['call_relations.py','build/authority.so','build/observed/harbour','call-client.prg','build/build.json','run']:
        path=prefix/'lib/hbci/current'/name
        path.rename(d/'backup')
        try:
            for action in ['missing','changed']:
                if action=='changed': path.write_bytes(b'divergent')
                error=install('verify',prefix,*args,ok=False)['error']
                assert name in error
                if name in ('call_relations.py','call-client.prg','build/authority.so'):
                    assert 'divergente' in invoke(*doctor,*args,ok=False)['reason']
                print(name,action,'rejected')
        finally: (d/'backup').replace(path)
    assert install('verify',prefix,*args)['installation']=='verified'

verify(p,d/'receipt')
install('bundle',p,'--bundle',bundle,'--compiler-source','.','--reference',d/'receipt')
target=d/'distribution-s1'
install('install',target,'--bundle',bundle,'--reference',d/'receipt.dist')
verify(target,d/'receipt.dist')
install('verify',target,'--reference',d/'receipt',ok=False)
