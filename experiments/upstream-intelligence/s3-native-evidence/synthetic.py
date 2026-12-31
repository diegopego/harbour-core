"""External oracles. Only the installed client is executed, never any subject."""
from pathlib import Path
import hashlib
import json
import sqlite3
import subprocess as sp
import sys

d = Path(sys.argv[1])
hb = Path.cwd()/'bin/linux/gcc/hbmk2'
release = d/'p/lib/hbci/current'
cli = d/'p/bin/hbci'
root = Path.cwd()/'utils/hbtest'
state = d/'state-clean'
client = d/'client'

def command(*args, code=0, data=None):
    r = sp.run(list(map(str,args)), cwd=d, capture_output=True, timeout=240, input=data)
    assert r.returncode == code, (args, r.returncode, r.stderr[-600:], r.stdout[:300])
    return r.stdout

def q(*args, code=0):
    b = command(cli,'--project',root,'--profile','core','--state-dir',state,*args,code=code)
    return json.loads(b) if not code else None

def at(build,*position,code=0):
    return q('product-provider','--build',build,'--id' if len(position)==1 else '--at',*position,code=code)

def out(case, **kw):
    print(json.dumps(dict(case=case, **kw)),flush=True)

def setup(name, files):
    global root,state
    root, state = d/name, d/(name+'-state')
    root.mkdir()
    for file, text in files.items():
        (root/file).write_text(text)
    q('init','--hbp','app.hbp','--native-evidence','--hbmk2',hb)
    return q('index')['summary']

def build():
    return q('build-product','--all-units')['build']

def site(b,*pos):
    r, = at(b,*pos)['rows']
    assert r['decision']=='link-proven' and r['execution']=='not-observed'
    return r

# Reduce hbtest.prg:147, rt_hvm.prg:52 and rt_miscc.c:49 to a mixed call.
files = {'app.hbp':'start.prg\nstage.prg\nend.prg\nhelper.c\n',
         'start.prg':'PROCEDURE Main()\n   Stage()\n   RETURN\n',
         'stage.prg':'#include "route.ch"\nFUNCTION Stage()\n   LOCAL f := {|| Lake() }\n#ifdef ALT\n   RETURN Other()\n#else\n   RETURN Lake()\n#endif\n',
         'route.ch':'#include "switch.ch"\n','switch.ch':'// control\n',
         'end.prg':'FUNCTION Lake()\n   RETURN 5\nFUNCTION Other()\n   RETURN 6\n',
         'helper.c':'int auxiliary(void) { return 1; }\n'}
idx=setup('mixed',files)
assert idx['accepted']==3
b=build()
pos=('start.prg',2,4)
head=site(b,*pos)['provider_source']
direct=site(b,'stage.prg',7,11)
nested=site(b,'stage.prg',3,19)
frame=nested['emission_scope']
assert frame['category']=='BLOCK' and frame['parent']==head['identity']
assert at(b,head['id'])['rows']==[direct] and at(b,frame['id'])['rows']==[nested]
assert direct['provider_source']['position']['line']==1
for name in ('app.hbp','switch.ch','helper.c'):
    f=root/name
    try:
        f.write_text(files[name]+'\n')
        assert at(b,*pos)['state']=='stale'
    finally:
        f.write_text(files[name])
    if name=="switch.ch":
        assert at(b,*pos)["state"]=="stale"
        q("update")
        b=build()
        head=site(b,*pos)["provider_source"]
        assert head["position"]["line"]==2
    assert site(b,*pos)['provider_source']==head
(root/'switch.ch').write_text('#define ALT\n')
assert at(b,*pos)['state']=='stale'
q('update')
new=build()
assert site(new,'stage.prg',5,11)['provider_source']['position']['line']==3
out('mixed',accepted=3,block=frame['identity'],parent=frame['parent'],restored=3,changed_leaf=3)
# Separate source token from product proof (N7 expanded).
setup('macro',{'app.hbp':'start.prg\nvia.prg\n','start.prg':'FUNCTION Main()\n   RETURN Temple()\n',
               'via.prg':'#define LAND Temple\nFUNCTION LAND()\n   RETURN 7\n'})
p=site(build(),'start.prg',2,11)
assert p['provider_source'] is None and p['first_missing']=='provider-source'
(root/'via.prg').write_text('\nFUNCTION Temple()\n   RETURN 7\n')
q('update')
assert site(build(),'start.prg',2,11)['provider_source']['position']['line']==2
out('macro',gap=p['first_missing'],restored=1)
# Exact N6 three. The generated choice package is not an input to app.hbp.
base = d/'base'
command('bash', Path(__file__).resolve().parent.parent/'native-product-provider/case.sh',base,hb)
idx=setup('three',{key:(base/key).read_text() for key in ('app.hbp','main.prg','middle.prg','leaf.prg')})
b=build()
head=site(b,'main.prg',3,15)['provider_source']
leaf=site(b,'middle.prg',2,15)
assert at(b,head['id'])['rows']==[leaf] and leaf['provider_source']['position']['line']==1
out('three',accepted=idx['accepted'],proved=2)
# HBC lookups refused even if the coordinator would only warn.
for name,lib in [('pair','choice1 choice2'),('weak','primary spare'),('dynamic','lagoon'),('twins','left')]:
    files={'app.hbp':'main.prg\nlink.hbc\n','main.prg':'FUNCTION Main()\n   RETURN 1\n','link.hbc':'libs='+lib+'\n'}
    idx=setup(name,files)
    assert idx['eligible']==0 and 'HBC' in idx['project_refusal'],idx
    out(name+'-gate',refusal=idx['project_refusal'])
