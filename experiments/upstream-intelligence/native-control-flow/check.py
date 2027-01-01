"""External assertions only. Never imported by the installed product."""
from pathlib import Path
from types import SimpleNamespace
import json
import subprocess as sp
import sys
import tempfile
import time

d = Path(sys.argv[1])
pkg = d/'p/lib/hbci/current'
cli = d/'p/bin/hbci'
sys.path.insert(0, str(pkg))
import flow
import live

hb = Path.cwd()/'bin/linux/gcc/hbmk2'
client = d/'flowclient'
sp.run([hb,pkg/'flow-client.prg','-gtstd','-autohbm-','-run-','-o'+str(client)],
       check=True,cwd=d,capture_output=True)
hbtest = Path('utils/hbtest/hbtest.prg')
browse = Path('src/rtl/browse.prg')


def out(**row):
    print(json.dumps(row), flush=True)


def read(unit, *options, status=0, prg=False):
    hbp = [unit.with_suffix('.hbp')] if unit==hbtest else []
    cmd = ([client,cli,unit,'include',*options,*hbp] if prg else
           [cli,'flow',unit,'--include','include',*options, *(['--hbp',*hbp] if hbp else [])])
    p = sp.run(list(map(str,cmd)),capture_output=True)
    assert p.returncode==status,(cmd,p.stderr[-500:])
    if not status:
        page = json.loads(p.stdout)
        assert page['version']==1 and page['schema']=='hbci.flow' and page['coverage']=='partial'
        assert page['execution']=='not-observed' and page['feasibility'] is None
        return page


def site(g,line):
    b, = [b for b in g['blocks'] if b['line']==line]
    return b


def targets(b):
    return [e['line'] for e in b['successors']]


def reach(g,b):
    index = {b['id']:b for b in g['blocks']}
    seen, work = {}, [b]
    while work:
        current = work.pop()
        if current['id'] not in seen:
            seen[current['id']] = current
            work.extend(index[e['id']] for e in current['successors'])
    return list(seen.values())


for unit in (hbtest,browse,Path('src/rtl/tlabel.prg'),Path('tests/while.prg'),Path('tests/ifelse.prg'),Path('tests/fornext.prg'),Path('tests/switch.prg')):
    start = time.monotonic()
    page = read(unit,'--all','--details')
    rows = page['rows']
    assert rows and all(g['entry'] for g in rows)
    for g in rows:
        idx = {b['id']:b for b in g['blocks']}
        for b in g['blocks']:
            assert b['points'] and (b['successors'] or b['terminal'] or b['boundary'])
            for e in b['successors']:
                dest = idx[e['id']]
                assert e['target']==dest['start']
                assert dict(e,id=b['id'],line=b['line']) in dest['predecessors']
    out(unit=str(unit),ms=round((time.monotonic()-start)*1000),config=page['config'],
        deps=len(page['dependencies']), scopes=len(rows),blocks=sum(g['block'] for g in rows),
        modules=sum(g['module'] for g in rows),
        counts={k:sum(g[k] for g in rows) for k in ('visits','later_visits','decisions','edges')},
        terminals=sum(len(g['exits']) for g in rows), boundaries=sum(len(g['boundaries']) for g in rows))
    def routine(name):
        g, = [g for g in rows if g['name']==name and not g['module']]
        out(routine=name,visits=g['visits'], later=g['later_visits'],
            decisions=g['decisions'],edges=g['edges'],exits=len(g['exits']))
        return g
    if unit in (hbtest,browse):
        at = 140 if unit==hbtest else 375
        response = read(unit,'--at',at)
        assert response==read(unit,'--at',at,prg=True)
        b, = response['rows'][0]['blocks']
        assert b['pp_module']==str(unit.resolve())
        assert response==read(unit,'--id',b['id'])==read(unit,'--id',b['id'],prg=True)
        read(unit,'--profile','other','--id',b['id'],status=3)
        before = read(unit,'--at',at,'--ancestors')['rows'][0]['blocks']
        assert before and before[0]==b
        out(line=at,ancestors=len(before)-1,client=2,stale=1)
    if unit==hbtest:
        g=routine('MAIN')
        assert site(g,140)['terminal'] and targets(site(g,145))==[147]
        assert site(g,179)['terminal'] and targets(site(g,139))==[140]
        assert all(len(targets(site(g,i)))==2 for i in [116,119,122,131])
        assert {b['line'] for b in before} >= {116,119,122,131,139}
        assert 140 not in {b['line'] for b in read(unit,'--at',147,'--ancestors')['rows'][0]['blocks']}
        assert {b['line'] for b in reach(g,site(g,131))} >= {140,145,147}
    elif unit==browse:
        g=routine('EXITKEY')
        assert targets(site(g,375))==[376,378,380,381,383]
        assert targets(site(g,380))==[381] and targets(site(g,381))==[382]
        assert targets(site(g,376))==[377] and targets(site(g,378))==[379]
        assert targets(site(g,383))==[385]
        exits=[]
        for line in (377,379,382,385):
            end, = [b for b in reach(g,site(g,line)) if b['terminal']]
            exits.append(end['id'])
            if line!=382:
                assert len(targets(site(g,line)))==2
        assert len(set(exits))==4
        g=routine('SKIPPED')
        for back,test,early,after in [(422,412,420,423),(430,425,428,431)]:
            assert targets(site(g,back))==[test] and targets(site(g,early))==[after]
            assert site(g,435) in reach(g,site(g,early))
        g=routine('BROWSE')
        assert site(g,84) and any(s['block'] and s['compiler_line']==84 for s in rows)
        assert any(s['block'] and s['compiler_line']==324 and s['decisions'] for s in rows)
    elif unit.name=='fornext.prg':
        g=routine('MAIN')
        assert g['decisions']==4 and site(g,38)['terminal']
        for line in [15,21,27,33]:
            branch, = [b for b in g['blocks'] if line in targets(b)]
            assert targets(branch)==[line,line+1] and branch in reach(g,site(g,line))
            assert site(g,line+3) in reach(g,site(g,line))
    elif unit.name=='switch.prg':
        g=routine('MAIN')
        assert targets(site(g,26))==[27,30,32] and targets(site(g,29))==[32]
        assert targets(site(g,36))==[37,39,41] and targets(site(g,38))==[39]
    elif unit.name=='while.prg':
        g=routine('MAIN')
        assert targets(site(g,7))==[9,8] and targets(site(g,8))==[7]
        assert targets(site(g,9))==[11] and site(g,11)['terminal']
    elif unit.name=='ifelse.prg':
        g=routine('TESTVALUE')
        for line,other in [(16,19),(19,22),(22,25),(25,29)]:
            assert targets(site(g,line))==[other,line+1]
        assert all(targets(site(g,i))==[30] for i in (17,20,23,26,29))
        assert targets(site(g,30))==[32] and targets(site(g,32))==[34] and site(g,34)['terminal']
        g=routine('MAIN')
        assert site(g,12) in reach(g,site(g,9)) and site(g,12)['terminal']
        assert any(e['target']<=b['start'] for b in g['blocks'] for e in b['successors'])
    else:
        g=routine('HBLABELFORM_INIT')
        assert len(g['boundaries'])==2 and site(g,185) and any(b['boundary'] for b in reach(g,site(g,158)))
        assert read(unit,'--at',158)['first_missing']=='sequence'


# Intervene on a single traversal after compilation, keeping the ABI 16 stream.
original = live.invoke
for cut in ('swap','remove'):
    def intervention(*args):
        result = original(*args)
        folder = args[2].parent
        if folder.name=='3':
            path = folder/'flow'
            assert (folder/'events').stat().st_size
            if cut=='remove':
                path.unlink()
            else:
                lines=path.read_bytes().splitlines(keepends=True)
                indexes=[i for i,l in enumerate(lines) if l.startswith(b'E hb_p_switch A ')]
                i,j=indexes[-4:-2]
                assert lines[i]!=lines[j]
                lines[i],lines[j]=lines[j],lines[i]
                path.write_bytes(b''.join(lines))
        return result
    live.invoke=intervention
    try:
        with tempfile.TemporaryDirectory(dir=d) as tmp:
            flow.collect(SimpleNamespace(unit=browse,include=Path('include'),hbp=None,profile='cut'),Path(tmp))
    except (FileNotFoundError,ValueError) as exc:
        assert ('different native replay' in str(exc) if cut=='swap' else exc.filename.endswith('/flow'))
        out(cut=cut,rejected=type(exc).__name__)
    else:
        raise AssertionError(cut)
    finally:
        live.invoke=original

# Minimal derivative of hbtest 126–145. Include changes only the PP input.
src=d/'help.prg'
ch=d/'help.ch'
src.write_text('#include "help.ch"\nPROCEDURE Main( x )\n   IF x == FLAG\n      RETURN\n   ENDIF\n   ? x\n   RETURN\n')
ch.write_text('#define FLAG 1\n')
old=read(src,'--at',4)
ch.write_text('#define FLAG 2\n')
new=read(src,'--at',4)
assert old['generation']!=new['generation'] and new['rows'][0]['blocks'][0]['terminal']
read(src,'--id',old['rows'][0]['blocks'][0]['id'],status=3)
out(ch='stale',independent='terminal')
