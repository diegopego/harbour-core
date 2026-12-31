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

def site(b,*pos):
    r, = at(b,*pos)['rows']
    assert r['decision']=='link-proven' and r['execution']=='not-observed'
    return r

def guard(page,b,pos,code=0):
    return command('/usr/bin/python3','-B',release/'product_guard.py',root,state,'core',b,*pos,
                   code=code,data=json.dumps(page).encode()).decode().strip()

page = json.loads((d/'clean.page').read_bytes())
b = page['build']
r, = page['rows']
target = r['provider_source']
position = ('hbtest.prg',147,4)
command(hb,release/'product-client.prg','-gtstd','-autohbm-','-run-',f'-o{client}')
for pos in (position,(r['id'],)):
    result = json.loads(command(client,cli,root,state,'core',b,*pos))
    assert result == at(b,*pos) == page and guard(page,b,pos)==r['id']
    guard(dict(page,version=2),b,pos,1)
    guard(dict(page,state='stale'),b,pos,1)
    guard(dict(page,rows=[]),b,pos,1)
body = at(b,target['id'])['rows']
assert body and all(row['emission_scope']['id']==target['id'] for row in body)
q('observe-link','--unit','hbtest.prg',code=3)
out('hbtest',client=2,guard_negative=6,body=len(body),build=b,slot=r['entry']['slot'],
    offset=r['entry']['relocation']['offset'],address=r['entry']['relative']['addend'],
    target=Path(target['unit']).name,line=target['position']['line'],control=page['control'])
# Challenge the live file set. Keep the recorded build and its normal console unchanged.
folder = Path(page['product']['path']).parent
for file in ('event1','observed-compile.json','observed-link.json','work/rt_miscc.o','ld.d',
             'work/hbtest.d','receipt.json','work/rt_hvm.o'):
    path = folder/file
    saved = path.read_bytes()
    try:
        path.write_bytes((folder/'work/hbtest.o').read_bytes() if file.endswith('hvm.o') else b'')
        altered = at(b,*position)
        assert altered['state']=='stale' and not altered['rows']
    finally:
        path.write_bytes(saved)
    assert at(b,*position) == page
out('physical-cuts',rejected=8,restored=8)
# The second invocation has a distinct path and receipt, but identical executable.
other = q('build-product','--unit','hbtest.prg')
assert other['product']['sha256']==page['product']['sha256'] and other['build']!=b
at(other['build'],r['id'],code=3)
at(other['build'],target['id'],code=3)
assert site(other['build'],*position)['id']!=r['id']
db = sqlite3.connect(next(state.glob('*/index.sqlite')))
def receipt(identity):
    return db.execute('SELECT snapshot,payload,inputs FROM build_evidence WHERE id=?',(identity,)).fetchone()

snapshot,raw,inputs = receipt(b)
for key in ('version','origin','recipe','generation','selection','mixed','C','fingerprints','protocol'):
    obj, hashes = json.loads(raw),json.loads(inputs)
    unit = obj['units'][str(r['generation'])]
    if key=='version': obj['format']=4
    if key=='origin': obj['origin']='hbmk2_final_gnu_v1'
    if key=='recipe': unit['recipe']=''
    if key=='generation': unit['generation']+=1
    if key=='selection': unit['slots']={}
    if key=='mixed': obj['commands']=json.loads(receipt(other['build'])[1])['commands']
    if key=='C': obj['execution']['c']=[]
    if key=='fingerprints': del hashes[str(folder/'work/rt_miscc.o')]
    if key=='protocol': obj['execution']['protocol']=2
    forged = hashlib.sha256(json.dumps([snapshot,'native',None,obj,hashes],sort_keys=True,
                                      separators=(',',':')).encode()).hexdigest()
    with db:
        db.execute("INSERT INTO build_evidence VALUES(?,?,NULL,'native',?,?)",
                   (forged,snapshot,json.dumps(obj),json.dumps(hashes)))
    try:
        at(forged,*position,code=3)
    finally:
        with db:
            db.execute('DELETE FROM build_evidence WHERE id=?',(forged,))
    assert at(b,*position)==page
db.close()
out('rekeyed',rejected=9,restored=9,cross_ids=2,identical_elf=other['product']['sha256'])
for hbp in ('tests/multifnc/multifnc.hbp','extras/httpsrv/uhttpd.hbp'):
    root = (Path.cwd()/hbp).parent
    state=d/'original-state'
    q('init','--hbp',Path(hbp).name,'--native-evidence','--hbmk2',hb)
    idx=q('index')['summary']
    assert idx['eligible']==0 and idx['project_refusal']
    q('build-product','--all-units',code=3)
    out(hbp,discovered=idx['discovered'],refusal=idx['project_refusal'].replace(str(Path.cwd()),'$ROOT'))
