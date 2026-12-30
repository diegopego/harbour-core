"""New physical oracles after the second freeze. No subject execution."""
import json
from pathlib import Path
import subprocess as sp
import sys
from copy import deepcopy

d = Path(sys.argv[1])
prefix = d/'current'
guard = prefix/'lib/hbci/current/guard.py'
app = d/'orchard'
app.mkdir()
sources = {
    'olive.prg': '''FUNCTION Olive( pit )
   RETURN PressOil( pit )
STATIC FUNCTION PressOil( grain )
   RETURN IF( grain, 12, 34 )
''',
    'peach.prg': '''FUNCTION Peach( fruit, peel )
   LOCAL jar := Stone( peel, fruit )
   RETURN jar
STATIC FUNCTION Stone( rind, pulp )
   RETURN iif( pulp, rind, pulp )
''',
    'echo.prg': '''#include "hbclass.ch"
CREATE CLASS OtherDesk
   METHOD GetReadVar() INLINE 7
ENDCLASS
FUNCTION GetReadVar()
   RETURN 23
FUNCTION OtherView( receiver )
   RETURN receiver:GetReadVar()
'''}
for name, source in sources.items():
    (app/name).write_text(source)
cmd = [prefix/'bin/hbci','--state-dir',d/'orchard-state','--project',app,'--profile','late']


def query(*args):
    return json.loads(sp.check_output([*cmd,*args]))


def check(page, accepted):
    result = sp.run([sys.executable,guard],input=json.dumps(page).encode(),capture_output=True)
    assert result.returncode == int(not accepted) and not result.stderr
    assert result.stdout == ((page['rows'][0]['id']+'\n').encode() if accepted else b'')


query('init','--file','olive.prg','--file','peach.prg','--file','echo.prg','-I',Path.cwd()/'include')
assert query('index')['summary']['accepted'] == 3
for name,line,col,callee,params,keyword in [
    ('olive.prg',2,11,'PRESSOIL',['GRAIN'],4),('peach.prg',2,17,'STONE',['RIND','PULP'],5)]:
    page = query('call-relations','--at',name,str(line),str(col))
    row, = page['rows']
    check(page,True)
    check(query('call-relations','--id',row['id'],'--details'),True)
    assert row['provider']['name'] == callee and [a['formal']['name'] for a in row['arguments']] == params
    ret, = row['returns']
    assert ret['keyword']['line'] == keyword and ret['expression']['site']['column'] == 11
    for key in ('consumers','parameter_slots','returns','arguments'):
        broken = deepcopy(page)
        broken['rows'][0][key].clear()
        check(broken,False)
    print(name,callee,params,keyword,ret['expression']['expanded'],'position, ID details, 4 cuts')
for action in ('functions','messages','classes'):
    data = query(action,'--unit','echo.prg','--name','GetReadVar')
    print(action,data['observed'],data.get('first_missing'))
    assert data['observed'] == int(action != 'classes')
    if action == 'classes':
        assert data['first_missing'] == 'authority.class_registration'
