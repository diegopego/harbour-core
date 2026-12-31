"""No installation, unknown receiver, absent provider and ambiguous selection."""
from pathlib import Path
import json
import subprocess as sp
import sys

d,p = map(Path,sys.argv[1:])
d.mkdir()
unit='decoy.prg'
(d/unit).write_text('''FUNCTION Decoy( x )
   x:AddMethod( "Glow", @LocalSky() )
   x:Keep( @MissingSky() )
   RETURN @LocalSky()
STATIC FUNCTION LocalSky()
   RETURN 19
''')
def q(*args):
    return json.loads(sp.check_output([p/'bin/hbci','--project',d,'--profile','outside',
                                       '--state-dir',d.parent/'decoy-state',*args]))
q('init','--file',unit,'--replace')
assert q('index')['summary']['accepted']==1
def at(line,col):
    return q('registration','--at',unit,line,col)['rows']
fake,=at('2','6')
ext,=at('3','6')
assert fake['receiver_class'] is None and fake['installation'] is None
assert fake['arguments'][1]['provider']['name']=='LOCALSKY'
arg,=ext['arguments']
assert arg['selection']['role']=='F' and arg['provider'] is None and arg['first_missing']=='local-provider'
assert not at('4','12')
print('decoy',fake['first_missing'],'external',arg['first_missing'],'standalone',len(at('4','12')))
