"""Run from repository root with private D and installations i<short sha>."""
from pathlib import Path
import os, subprocess as sp, json, sys, time, tempfile, hashlib
D=Path(os.environ['D'])
cases={
'plain':'FUNCTION F( @ )\nRETURN @ + @',
'twin':'FUNCTION F( @ ) // x\nRETURN @\nFUNCTION G( x )\nRETURN x',
'omit':'FUNCTION F( @ )\nRETURN IIf( @, , @ )',
'each':'FUNCTION F( @ )\nLOCAL z\nFOR EACH z IN @\n   OutStd( z )\nNEXT\nRETURN @',
'dead':'FUNCTION F( @ )\nRETURN IIf( .T., Live( @ ), Dead( 1 ) )',
'ghost':'FUNCTION F( @ )\nRETURN IIf( .T., @, Dead( @ ) )',
'live':'FUNCTION F( @ )\nRETURN Live( @ )',
'pp':'#define TargetLong 88\nFUNCTION F( @ )\nRETURN @',
'macro':'FUNCTION F( @ )\nRETURN &@',
'block':'FUNCTION F( @ )\nRETURN {|| @ }',
'capture':'FUNCTION F( @, TargetLong )\nRETURN @ + TargetLong',
'pair':'FUNCTION F( @, y )\nRETURN @ - y',
'write':'FUNCTION F( a )\nLOCAL @\n@ := a\nRETURN @',
'stable':'#define K 8\nFUNCTION F( @ )\nRETURN @ + K',
'fold':'FUNCTION F( @ )\nRETURN Len( "abc" ) + @',
}
def inputs():
    for key,s in cases.items():
        yield key,(s.replace('@','x')+'\n').encode(),(s.replace('@','TargetLong')+'\n').encode(),False
    for key,old,n in [('setta','nSize',2),('input','xPrompt',2),('devoutp','xValue',3),
                      ('dbstruxu','aStruct',2),('readvar','cVarName',4)]:
        b=next(Path('src').rglob(key+'.prg')).read_bytes()
        s=b.replace(b't_cVarName',b'@@')
        assert s.count(old.encode())==n and b'@@' not in b
        yield key,b,s.replace(old.encode(),b'TargetLong').replace(b'@@',b't_cVarName'),True

def test(v,k,b,w,real,profile='r4',flags=None,at=None,to='TargetLong',repeat=1):
    p=D/'units'/k
    p.mkdir(parents=True,exist_ok=True)
    f=p/(k+'.prg')
    if not f.exists(): f.write_bytes(b)
    assert f.read_bytes()==b
    cmd=[D/('i'+v)/'bin/hbci','--project',p,'--state-dir',D/('state'+v),'--profile',profile]
    def run(*args):
        t=time.monotonic()
        r=sp.run(cmd+list(args),capture_output=True)
        ms=(time.monotonic()-t)*1000
        (D/(v+'-'+k+'-'+args[0])).write_bytes(r.stdout+r.stderr)
        if not r.stdout: raise Exception(r.stderr[:400])
        return json.loads(r.stdout),round(ms,2)
    if not at:
        i=next(i for i,(a,c) in enumerate(zip(b,w)) if a!=c)
        at=[b.count(b'\n',0,i)+1,i-b.rfind(b'\n',0,i)]
    run('init','--file',f.name,'--replace',*(flags if flags!=None else (['-D','HB_CLP_UNDOC'] if real else [])))
    idx,_=run('index')
    assert idx['summary']['accepted']==1
    for j in range(repeat):
        a,ms=run('rename' if v=='740374a9' else 'rename-preview','--at',f.name,*map(str,at),'--to',to)
        print(v,k,at,ms,a.get('decision'),a.get('reason',a.get('rule','')),len(a.get('changes',[])),flush=True)
        assert f.read_bytes()==b
        if a.get('decision')!='preview':
            assert a['decision']=='refused' and 'diff' not in a
            continue
        facts={tuple(x['interval']):x['fact'] for x in a['evidence']}
        decl,*refs=[(x['start'],x['end']) for x in a['changes']]
        assert facts[decl][0]=='declaration'
        roles={'enum':'A','enumfirst':'AAR','iter':'AR','write':'WR'}.get(k,'R'*len(refs))
        for pos,r in zip(refs,roles,strict=True):
            assert facts[pos][:4]==['reference',facts[decl][1],list(decl),r]
        with tempfile.TemporaryDirectory(dir=D) as td:
            q=Path(td)/f.name
            q.write_bytes(b)
            sp.run(['patch','-s','-F0','-p1'],input=a['diff'].encode(),cwd=td,check=True)
            c=b
            for x in reversed(a['changes']):
                i,h=x['start'],x['end']
                assert b[i:h]==x['before'].encode() and hashlib.sha256(b[i:h]).hexdigest()==x['sha256']
                c=c[:i]+x['after'].encode()+c[h:]
            assert c==q.read_bytes()==w
if __name__=='__main__':
    for v in sys.argv[1:]:
        for case in inputs(): test(v,*case)
