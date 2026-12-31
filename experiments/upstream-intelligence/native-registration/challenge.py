"""External oracle. Build the client only. Never run the indexed units."""
from pathlib import Path
import json
import sqlite3
import subprocess as sp
import sys
import time

d, prefix, lab = map(lambda p: Path(p).resolve(), sys.argv[1:4])
core = Path.cwd()
include = core/'include'
cli = prefix/'bin/hbci'
client = d/'client'
d.mkdir()
sp.run([core/'bin/linux/gcc/hbmk2', prefix/'lib/hbci/current/registration-client.prg',
        '-gtstd', '-o'+str(client)], check=True, stdout=sp.DEVNULL)


def call(args, ok=True):
    p = sp.run(args, capture_output=True)
    assert p.returncode == (0 if ok else 3) and b'Traceback' not in p.stderr, (args,p.stdout[:500],p.stderr)
    return json.loads(p.stdout if ok else p.stderr)


def profile(folder, name, unit, warnings=3, flags=(), exe=cli):
    state = d/('state-'+name)
    cmd = [exe,'--project',folder,'--state-dir',state,'--profile',name]
    def query(*args, ok=True):
        return call(cmd+list(map(str,args)),ok)
    query('init','--file',unit,'-I',include,'--warnings',warnings,*flags)
    result = query('index')
    assert result['summary']['accepted']==1, (name,result)
    return query,state


def at(q, unit, line, col):
    page = q('registration','--at',unit,line,col)
    assert page['schema']=='hbci.registration' and page['version']==1 and page['state']=='current'
    assert all(r['installation'] is r['dispatch'] is r['runtime_session'] is r['receiver_class'] is None
               for r in page['rows'])
    return page


def single(page, kind='send'):
    row, = [r for r in page['rows'] if r['kind']==kind]
    return row


def check(q, unit, line, col, label, body, target, declared=True):
    page = at(q, unit, line, col)
    row = single(page)
    assert row['selector']=='ADDMETHOD' and row['first_missing']=='receiver-class'
    assert row['receiver']['expanded']=='OCLASS'
    assert page['counts']==dict(send=1,declaration=int(declared)), page['counts']
    if declared:
        decl = single(page,'declaration')
        assert decl['selector']==label.upper()
        assert single(q('registration','--id',decl['id']),'declaration')==decl
    assert single(q('registration','--id',row['id']))==row
    lit,ref,_ = row['arguments']
    assert lit['literal']==label and ref['role']=='function_ref' and ref['selection']['role']=='F'
    assert ref['provider']['name']==body and ref['symbol']['target']==ref['provider']['identity']
    assert ref['provider']['static'] and any(p['line']==target and p['file'].endswith(unit)
                                            for p in ref['provider']['direct_sources'])
    assert row['products'] and ref['expression']['expanded']==body
    print(unit,line,row['owner']['name'],label,body,target,'decl',declared)
    return row


unit = 'src/rtl/tgetlist.prg'
for w in (1,3):
    name = 'w'+str(w)
    q,state = profile(core,name,unit,w)
    for line,label,body,target in [(82,'Settle','HBGETLIST_SETTLE',656),(83,'Reader','HBGETLIST_READER',234),
                                   (89,'GetReadVar','HBGETLIST_GETREADVAR',755)]:
        row = check(q,unit,line,11,label,body,target,w==3)
        assert row['owner']['name']=='HBGETLIST'
        assert any(p['file'].endswith('hbclass.ch') and p['line']==284 for p in row['sources'])
    if w==3:
        q('registration','--id',old,ok=False)
    old = row['id']
    cmd = [client,cli,core,state,name]
    for args in ([unit,'89','11'],[old]):
        assert single(call(cmd+args))==row
    start = time.monotonic()
    detailed = q('registration','--id',old,'--details')
    assert single(detailed)['origins']
    print(name,'detail_ms',round(1000*(time.monotonic()-start),2),row['products']['tgetlist.c']['sha256'])
    uses = at(q,unit,750,17)
    assert sorted(r['selector'] for r in uses['rows'])==['GETREADVAR','READVAR'] and uses['resolution']=='ambiguous'
    assert all(r['first_missing']=='direct-function-reference' for r in uses['rows'])

folder = d/'sources'
folder.mkdir()
unit = 'control.prg'
(folder/unit).write_bytes((lab/unit).read_bytes())
for w in (1,3):
    for flip in (False,True):
        q,state = profile(folder,f'ctrl{w}{int(flip)}',unit,w,['-D','FLIP'] if flip else [])
        a = check(q,unit,14 if flip else 16,12,'Mark','INDIGO' if flip else 'OCHRE',26 if flip else 24,w==3)
        b = check(q,unit,21,12,'Mark','INDIGO',26,w==3)
        assert a['id']!=b['id'] and a['owner']['name']=='PEBBLE' and b['owner']['name']=='MIST'
        assert not at(q,unit,28,10)['rows'] and not at(q,unit,31,12)['rows']
        assert single(at(q,unit,33,13))['first_missing']=='direct-function-reference'
        if flip:
            q('registration','--id',previous,ok=False)
        previous = a['id']

# Reserved designs after freezing. Expectations come from literal fixture coordinates.
for name, parent, derived, selector, left, right, padding in [
        ('delta','Fern','Willow','Tilt','Rivet','Elm',2),
        ('ridge','Linen','Amber','Glide','Flax','Pearl',7)]:
    unit = name+'.prg'
    header = folder/(name+'.ch')
    def swap(x,y):
        header.write_text(f'#define FIRST {x}\n#define OTHER {y}\n')
    swap(left,right)
    lines = ['#include "hbclass.ch"',f'#include "{name}.ch"', 'DECLARE Phantom Echo()']+['']*padding
    lines += [f'CREATE CLASS {parent}',f'   MESSAGE {selector} EXTERN FIRST','ENDCLASS','',
              f'CREATE CLASS {derived} FROM {parent}',f'   MESSAGE {selector} EXTERN OTHER','ENDCLASS',
              f'STATIC FUNCTION {right}()', '   RETURN 4', f'STATIC FUNCTION {left}()', '   RETURN 5',
              f'FUNCTION {selector}()', '   RETURN NIL', 'FUNCTION Twin( o )',
              f'   o:Pack( @{left}(), @{right}() )', '   RETURN o:Wrap( o:Pick() )']
    (folder/unit).write_text('\n'.join(lines)+'\n')
    q,state = profile(folder,name,unit)
    first = 5+padding
    decl = single(at(q,unit,3,17),'declaration')
    assert decl['declaring_class']=='PHANTOM' and not at(q,unit,3,17)['counts']['send']
    for iteration in (0,1):
        if iteration:
            swap(right,left)
            assert q('registration','--id',old)['state']=='stale'
            assert q('update')['summary']['accepted']==1
            q('registration','--id',old,ok=False)
        pair = [(left,first+8),(right,first+6)]
        if iteration:
            pair.reverse()
        a,b = [check(q,unit,line,12,selector,body.upper(),target)
               for line,(body,target) in zip((first,first+4),pair)]
        old=a['id']
        assert a['owner']['name']==parent.upper() and b['owner']['name']==derived.upper()
        assert not at(q,unit,first+10,10)['rows']
        twin = single(at(q,unit,first+13,6))
        assert [x['provider']['name'] for x in twin['arguments']]==[left.upper(),right.upper()]
        candidates = at(q,unit,first+14,21)
        assert candidates['resolution']=='ambiguous' and candidates['counts']['send']>1
    dbfile, = state.rglob('index.sqlite')
    with sqlite3.connect(dbfile) as db:
        (gen,raw),(_,prior) = db.execute('SELECT id,provenance FROM generation ORDER BY id DESC LIMIT 2')
        for part in ('relations','collection','expression_origins','origin_graph'):
            data = json.loads(raw)
            data[part] = json.loads(prior)[part]
            if data==json.loads(raw):
                continue
            db.execute('UPDATE generation SET provenance=? WHERE id=?',(json.dumps(data),gen))
            db.commit()
            q('registration','--id',old,ok=False)
            print('rejected mixed',name,part)
        db.execute('UPDATE generation SET provenance=? WHERE id=?',(raw[:-15],gen))
        db.commit()
        q('registration','--id',old,ok=False)
        db.execute('UPDATE generation SET provenance=? WHERE id=?',(raw,gen))
        db.commit()
        assert single(q('registration','--id',old))==a
print('challenge complete')
