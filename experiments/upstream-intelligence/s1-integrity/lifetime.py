"""Log physical list lifetimes in one private build. No pointer is persisted by HBCI."""
from pathlib import Path
import json, subprocess as sp, sys, uuid
d=Path(sys.argv[1])
s=Path(__file__).resolve().parent
h=s.parent/'hbci'
sys.path.insert(0,str(h/'tests'))
from replay_install import materialize
pkg=d/'trace-source'
materialize((s/'PRODUCT').read_text().strip(),pkg)
observer=pkg/'hbci_runtime/observer.c'
src=observer.read_text()
for anchor,hook in [
    ('node->arguments = arity ? call->value.asFunCall.pParms : NULL;',
     'if( node->arguments ) fprintf( stderr, "OPEN %p %lu\\n", (void *) node->arguments, node->id );'),
    ('void hbci_arguments_end( PHB_EXPR call )\n{\n   UP17_LINK * node = find( expressions, call );',
     'if( node && node->arguments ) fprintf( stderr, "END %p %lu\\n", (void *) node->arguments, node->id );'),
    ('void up17_expr_end( PHB_EXPR expr )\n{','fprintf( stderr, "FREE %p\\n", (void *) expr );')]:
    assert src.count(anchor)==1
    src=src.replace(anchor,anchor+'\n   '+hook)
observer.write_text(src)
sp.run([sys.executable,pkg/'install.py','install','--prefix',d/'trace','--compiler-source','.'],check=True)
installed=d/'current/lib/hbci/current'
sys.path.insert(0,str(installed))
from live import recipe,invoke
from transport import decode
unit=d/'lifetime.prg'
body=['FUNCTION Loom( x, y )','   LOCAL z']
for _ in range(48):
    body.extend(['   z := Twist( Twist( x, y ), Twist( y, x ) )',
                 '   z := Twist( Chr( 65 ), y )',
                 '   z := { Twist( x, y ), Twist( y, x ) }[ 1 ]',
                 '   z := IIf( .T., Twist( y, x ), Twist( x, y ) )'])
body+=['   RETURN z','STATIC FUNCTION Twist( north, south )','   RETURN north']
unit.write_text('\n'.join(body)+'\n')
cfg=recipe(d,unit,[],[],0,installation=installed,cwd=d)
run=uuid.uuid4().hex
for key in ('current','trace'):
    path=d/(key+'.tsv')
    proc,products,_,ms=invoke(cfg,d/key/'lib/hbci/current/build/observed/harbour',d/('out-'+key),run,path)
    assert proc.returncode==0
    payload=path.read_bytes()
    if key=='current':
        original=payload,products
    else:
        assert original==(payload,products)
    print(key,len(payload),ms)
data=decode(payload,run,cfg,0)['evidence']
active={}
retired=set()
ended=set()
reuse=opened=0
for line in proc.stderr.decode().splitlines():
    fields=line.split()
    if not fields or fields[0] not in ('OPEN','END','FREE'): continue
    action,address,*entry=fields
    if action=='OPEN':
        assert address not in active
        opened+=1
        reuse+=address in retired
        retired.discard(address)
        active[address]=entry
    elif action=='END':
        assert active.pop(address)==entry
        ended.add(address)
    else:
        assert address not in active
        if address in ended:
            ended.remove(address)
            retired.add(address)
assert not active and not ended and reuse>0
print('lists',opened,'reuse-after-dealloc',reuse)
graph=data['relations']
edges=graph['edges']
origins=data['expression_origins']
assert len({e['parent'] for e in edges if e['role']=='push'})>100
for i in range(48):
    line=3+i*4
    def node(col):
        k,=[k for k,r in origins.items() if r['site'] and (r['site']['line'],r['site']['column'])==(line,col)]
        return k
    for parent,children in [(9,[16,31]),(16,[23,26]),(31,[38,41])]:
        owner=node(parent)
        for role in ('argument','push'):
            assert [(e['position'],e['child']) for e in edges if e['parent']==owner and e['role']==role]==[
                (i,node(col)) for i,col in enumerate(children,1)]
print('nested-and-adjacent',48*6)
