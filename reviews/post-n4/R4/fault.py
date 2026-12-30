"""Private process, installed modules, no changes to release."""
import sys, os
from pathlib import Path
D=Path(os.environ['D'])
v,mode,k=sys.argv[1:]
sys.path.insert(0,str((D/('i'+v)/'lib/hbci/current').resolve()))
import preview,cli
import transport
decode=preview.decode
def cut(payload,*args,**kwargs):
    if k!='plain' and mode.startswith('wire'):
        rows=payload.splitlines(keepends=True)[:-1]
        tag={'wireseal':b'coverage\t','wirebind':b'bind\t','wireout':b'\treduce-out\t'}[mode]
        del rows[next(i for i,r in enumerate(rows) if tag in r)]
        body=b''.join(rows)
        payload=body+f'end\t{len(rows)}\t{transport.checksum(body)}\t0\n'.encode()
    return decode(payload,*args,**kwargs)
preview.decode=cut
original=preview.compile_pair
def inject(folder,label,*args):
    target=k!='plain' and (label=='candidate' or mode.startswith('all'))
    global baseline
    if target and mode=='skip':
        return baseline
    result=original(folder,label,*args)
    if label=='baseline': baseline=result
    if target:
        data=result[0]
        if mode.endswith('coverage'): data['proof']['obligation'].pop()
        if mode.endswith('edge'): data['proof']['binding'].pop()
        if mode.endswith('step'):
            row,=[r for r in data['evidence']['expression_origins'].values() if r['decision']=='reduced']
            assert row['steps'].pop()['phase']=='reduce-out'
        if mode=='swap':
            a,b=data['references']
            assert a['identity']!=b['identity']
            a['identity'],b['identity']=b['identity'],a['identity']
    return result
preview.compile_pair=inject
sys.argv=['hbci','--project',str(D/'units'/k),'--state-dir',str(D/('state'+v)),'--profile','r4','rename-preview','--at',k+'.prg','1','13','--to','TargetLong']
sys.exit(cli.main())
