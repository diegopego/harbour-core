"""New sources after the product freeze. Compile, never execute, the subjects."""
import json
from pathlib import Path
import subprocess as sp
import sys
from time import perf_counter

d = Path(sys.argv[1])
prefix = d/'current'
release = prefix/'lib/hbci/current'
cli = prefix/'bin/hbci'
work = d/'challenge-s2'
work.mkdir(exist_ok=True)
client = work/'reader'
sp.run([Path.cwd()/'bin/linux/gcc/hbmk2',release/'call-client.prg','-gtcgi','-quiet','-o'+str(client)],
       cwd=work,check=True,capture_output=True)
fixtures = {
    'kite.prg': '''FUNCTION Kite( sky, reed )
   LOCAL tail := LoopTie( reed, sky )
   RETURN tail
STATIC FUNCTION LoopTie( knot, lace )
   RETURN lace + knot
''',
    'lagoon.prg': '''FUNCTION Lagoon( rain )
   DriftOut( rain )
   RETURN Reef( Reef( rain ) )
STATIC FUNCTION Reef( coral )
   RETURN coral
'''}

for filename,source in fixtures.items():
    (work/filename).write_text(source)

for file,line,col,provider,formals,ret,role,receiver in [
        ('kite.prg',2,18,'LOOPTIE',['KNOT','LACE'],5,'assigned','TAIL'),
        ('lagoon.prg',3,11,'REEF',['CORAL'],5,'return',None),
        ('lagoon.prg',3,17,'REEF',['CORAL'],5,'argument',None),
        ('lagoon.prg',2,4,None,[],None,None,None),
        ('src/rtl/browse.prg',356,15,'EXITKEY',['LAPPEND'],[377,379,382,385],'assigned','NKEY')]:
    project = work if file in fixtures else Path.cwd()
    state = d/'independent'/Path(file).stem
    profile = 's2'
    command = [cli,'--project',project,'--state-dir',state,'--profile',profile]
    if not state.exists():
        sp.check_output(command+['init','--file',file,'-I',Path.cwd()/'include'])
        assert json.loads(sp.check_output(command+['index']))['summary']['accepted'] == 1
    start = perf_counter()
    args = [file,str(line),str(col)]
    raw = sp.check_output(command+['call-relations','--at',*args])
    ms = round(1000*(perf_counter()-start),2)
    reader = sp.check_output([client,cli,project,state,profile,*args])
    assert json.loads(reader) == json.loads(raw)
    row, = json.loads(raw)['rows']
    for payload in (raw,reader):
        result = sp.run([sys.executable,release/'guard.py'],input=payload,capture_output=True)
        assert result.returncode == int(not provider) and not result.stderr, (file,line,row['first_missing'])
        assert result.stdout == ((row['id']+'\n').encode() if provider else b'')
    if provider:
        assert row['provider']['name'] == provider
        assert [a['formal']['name'] for a in row['arguments']] == formals
        assert [r['keyword']['line'] for r in row['returns']] == (ret if isinstance(ret,list) else [ret])
        parent, = row['consumers']
        assert parent['role'] == role
        if receiver:
            assert parent['receivers'][0]['expression']['bindings'][0]['declaration']['name'] == receiver
        if file == 'kite.prg':
            assert [a['expression']['expanded'] for a in row['arguments']] == ['REED','SKY']
        if role == 'return':
            nested = row['arguments'][0]['expression']['id']
        if role == 'argument':
            assert row['id'] == nested
    else:
        assert row['provider'] is None and row['first_missing']['destination'] == 'provider-selection'
        assert row['arguments'][0]['formal'] is None
    print(file,line,col,provider or 'provider-selection',formals,ret,role,receiver,len(raw),'bytes',ms,'ms')
