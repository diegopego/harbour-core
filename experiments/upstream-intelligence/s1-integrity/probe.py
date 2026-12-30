"""Black-box controls shared by N4 and S1. Only corrupt disposable evidence."""
import hashlib, json, os, sqlite3, subprocess as sp, sys
from pathlib import Path

D, R, r1, policy = map(Path, sys.argv[1:5])
os.environ['D'] = str(D)
P = r1/'prefix'
fixed = sys.argv[5] == 'after'
def run(*cmd):
    p = sp.run(cmd, capture_output=True)
    assert p.returncode in (0,1,3), (cmd,p.stderr)
    return p.returncode, json.loads(p.stdout or p.stderr)

codes = dict(line.split() for line in (r1/'codes').read_text().splitlines())
assert len(codes)==69
for key in ('firsta','firstb','okb','noa','rc','firstc','idc'):
    for tag in (key,'h'+key):
        if tag not in codes: continue
        v = json.loads((r1/'log'/tag).read_bytes()) if tag!='idc' else {}
        print(tag,codes[tag],*[v.get(k) for k in ('state','resolution','observed','decision')],v.get('reason','').split('\n')[0])
        if key=='noa':
            assert 'W0002' in v['reason'] and 'E0003' in v['reason']
            assert ('E0003' in v['reason'].splitlines()[0])==fixed
        if key in ('firstb','okb'): assert v['state']=='stale' and codes[tag]=='0'
        if key=='rc': assert v['resolution']=='unknown'
        if key in ('firsta','firstc'): assert v['rows'][0]['arguments'][0]['formal']
def setup(k,body,p=P,filename='a.prg'):
    root=D/'units'/k
    root.mkdir(parents=True,exist_ok=True)
    (root/filename).write_text(body)
    cmd=[p/'bin/hbci','--project',root,'--state-dir',D/'stateX','--profile','r4']
    assert run(*cmd,'init','--replace','--file',filename)[0]==0
    assert run(*cmd,'index')[1]['summary']['accepted']==1
    return cmd
(D/'iX').symlink_to(P, target_is_directory=True) if not (D/'iX').exists() else None
for mode,key,body in [('allstep','chr','FUNCTION F( x )\nRETURN Chr( 65 ) + x\n'),
                      ('alledge','pair','FUNCTION F( x, y )\nRETURN x - y\n')]:
    setup(key,body,filename=key+'.prg')
    code,v=run('/usr/bin/python3','-B',R/'R4/fault.py','X',mode,key)
    print(mode,code,v['decision'],v.get('reason'))
    assert (code,v['decision'])==((3,'refused') if fixed else (0,'preview'))
src='FUNCTION Mint()\n   RETURN {|| Etch( 45 )}\nFUNCTION Lime()\n   RETURN NIL\n'
cmd=setup('gate',src)
page=run(*cmd,'audit','--unit','a.prg','--name','Etch')[1]
pin=hashlib.sha256(json.dumps(page,sort_keys=True,separators=(',',':')).encode()).hexdigest()
root=cmd[2]
(root/'a.prg').write_text(src.replace('Mint','Temp').replace('Lime','Mint').replace('Temp','Lime'))
assert run(*cmd,'update')[1]['summary']['accepted']==1
for strict in (False,True):
    rule=dict(project=str(root),profile='r4',level='block',unit='a.prg',name='Etch',
              require_coverage=strict,baseline=dict(audit=page,digest=pin))
    (D/'rule').write_text(json.dumps([rule]))
    c,v=run(sys.executable,policy,D/'rule',root,'r4',cmd[4],'--cli',cmd[0])
    change,=v['migration']['changes']
    print('Mint-Lime',strict,c,change['status'],change.get('reason'),v['certification'])
    assert (c!=0 and change['status'] in ('new','review') and change['reason']) if fixed else (change['status']=='existing' and c==3*strict)
f=P/'lib/hbci/current/build/authority.so'
f.rename(D/'saved')
try:
    for query in [('doctor',),('functions','--name','Mint')]:
        c,v=run(*cmd,*query)
        print(query[0],c,v.get('error'),v.get('installation'))
        assert c==(3 if fixed or query[0]!='doctor' else 0)
finally: (D/'saved').rename(f)
cmd=setup('tray','FUNCTION Ice( cube AS NUMERIC )\n   LOCAL tray AS LOGICAL := cube\n   LOCAL spare\n   RETURN tray\n')
def at(*args): return run(*cmd,'declared-type',*args)
pos=['--at','a.prg','2','10']
tray=at(*pos)[1]['rows'][0]
assert tray['declaration']['token']=='AS_LOGICAL'
assert at('--at','a.prg','3','10')[1]['resolution']=='absent'
for file in cmd[4].glob('*/index.sqlite'):
    db=sqlite3.connect(file)
    row=db.execute('select provenance from generation where unit=? and id=?',(str(cmd[2]/'a.prg'),tray['generation'])).fetchone()
    if row: break
else: raise AssertionError()
data=json.loads(row[0])
types=data['declared_types']
types[tray['id'].split(':')[-1]]=next(x for x in types.values() if x.get('token')=='AS_NUMERIC')
db.execute('update generation set provenance=? where id=?',(json.dumps(data),tray['generation']))
db.commit()
for args in (pos,['--id',tray['id']]):
    c,v=at(*args)
    print('TRAY',args[0],c,v.get('resolution'),v.get('error'),[i['declaration'].get('token') for i in v.get('rows',[])])
    assert (c==3 and 'declaração indexada divergente' in v['reason']) if fixed else v['rows'][0]['declaration']['token']=='AS_NUMERIC'
for cut in ('push','receiver'):
    cmd=setup(cut,(R/'R1/extra/ponte.prg').read_text(),D/cut)
    c,v=run(*cmd,'call-relations','--at','a.prg','2','18')
    client=run(r1/'call',cmd[0],cmd[2],cmd[4],'r4','a.prg','2','18')
    assert client==(c,v) and c==0
    x,=v['rows']
    a,=x['arguments']
    b,=x['consumers']
    print(cut,c,a['push_confirmed'],bool(a['formal']),b['role'],len(b['receivers']),x['first_missing'])
    assert x['provider'] and x['returns'] and b['role']=='assigned'
    assert bool(a['formal'])==a['push_confirmed']==(cut=='receiver')
    assert bool(b['receivers'])==(cut=='push')
    if fixed: assert x['first_missing'][cut]
    if fixed:
        gaps=x['first_missing']
        assert gaps['consumer'] is None and gaps['arguments'] is None
        if cut=='push':
            assert gaps['push']=='argument-push' and gaps['formal']=='formal-association'
        else:
            assert gaps['receiver']==b['first_missing']=='receiver-expression'
        assert sp.run([sys.executable,P/'lib/hbci/current/guard.py'],input=json.dumps(v).encode()).returncode==1
