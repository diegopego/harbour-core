"""New physical oracle outside the frozen package. No application execution."""
from pathlib import Path
import json,sqlite3,subprocess as sp,sys
d=Path(sys.argv[1])
project=d/'new-s1'
project.mkdir()
unit=project/'tide.prg'
unit.write_text("""FUNCTION Tide( lark AS NUMERIC, ibis )
   LOCAL keel := Bay( ibis )
   LOCAL bird := @Bay()
   Bay( lark )
   RETURN Bay( Bay( lark ) ) + Bay( ibis )
STATIC FUNCTION Bay( tern )
   RETURN tern
""")
state=d/'new-state'
release=d/'current/lib/hbci/current'
guard=release/'guard.py'
def query(*args,version='current',code=0):
    p=sp.run([d/version/'bin/hbci','--project',project,'--state-dir',state,'--profile','salt',*args],capture_output=True)
    assert p.returncode==code,(p.stdout,p.stderr)
    return json.loads(p.stdout or p.stderr)
def test(page,allowed):
    result=sp.run([sys.executable,guard],input=json.dumps(page).encode(),capture_output=True)
    assert result.returncode==int(not allowed) and bool(result.stdout)==allowed
for v in ('abi15','current'):
    if v=='abi15':
        query('init','--file',unit.name,version=v)
    else:
        old=query('declared-type','--at',unit.name,'1','16')
        assert old['state']=='stale' and not old['rows']
    assert query('index',version=v)['summary']['accepted']==1
    assert query('declared-type','--at',unit.name,'1','16',version=v)['resolution']=='explicit'
print('N4 stale, fresh explicit')
def call(line,col,ok=True):
    page=query('call-relations','--at',unit.name,str(line),str(col))
    test(page,ok)
    row,=page['rows']
    assert row['execution']=='not-observed' and row['data_dependence'] is None
    if ok:
        assert row['arguments'][0]['formal']['name']=='TERN'
        assert row['returns'][0]['keyword']['line']==7
    return row
first=call(2,18)
assert first['consumers'][0]['receivers'][0]['expression']['bindings'][0]['declaration']['name']=='KEEL'
assert call(3,19,False)['first_missing']=='no-invocation'
assert call(4,4)['result_use']=='discard'
outer=call(5,11)
inner=call(5,16)
adjacent=call(5,32)
assert outer['arguments'][0]['expression']['id']==inner['id']
for row,name in [(inner,'LARK'),(adjacent,'IBIS')]:
    assert row['arguments'][0]['expression']['bindings'][0]['declaration']['name']==name
print('calls 5, reference 1, assignment, discard, nesting and adjacent identities')
page=query('call-relations','--id',first['id'])
test(dict(page,rows=page['rows']*2),False)
test(dict(page,observed=2),False)
page['rows'][0]['arguments'][0]['formal']=None
test(page,False)
absent=query('declared-type','--at',unit.name,'1','33')
assert absent['resolution']=='absent'
item=absent['rows'][0]
with sqlite3.connect(next(state.glob('*/index.sqlite'))) as db:
    db.execute('DELETE FROM declaration_receipt WHERE generation=?',(item['generation'],))
assert 'recibo' in query('declared-type','--id',item['id'],code=3)['reason']
print('guard negatives 3, missing receipt refused')
