"""Installed consultation and independent binary controls, no subject execution."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import struct
import subprocess as sp
import sys

d = Path(sys.argv[1])
cli, pkg = d/'p/bin/hbci', d/'p/lib/hbci/current'
hb = Path.cwd()/'bin/linux/gcc/hbmk2'
client = d/'client'
sp.run([hb, pkg/'product-client.prg', '-gtstd', '-autohbm-', '-run-', '-o'+str(client)],
       cwd=d, capture_output=True, check=True)


def symbols(raw):
    # Independent check with ELF64 file offsets, no runtime import.
    sh = struct.unpack_from('<Q', raw, 40)[0]
    sections = [struct.unpack_from('<IIQQQQIIQQ', raw, sh+64*i)
                for i in range(struct.unpack_from('<H', raw, 60)[0])]
    table, = [h for h in sections if h[1] == 2]
    strings = sections[table[6]][4]
    for pos in range(table[4], table[4]+table[5], 24):
        n, tag, _, idx, value, size = struct.unpack_from('<IBBHQQ', raw, pos)
        yield raw[strings+n:raw.index(0, strings+n)].decode(), tag, idx, value, size


def oracle(s, final):
    a, m = s['archive'], s['member']
    raw = sp.check_output(['ar', 'p', a['path'], m['name']])
    assert sha256(raw).hexdigest() == m['sha256']
    assert Path(a['path']).read_bytes()[m['offset']+60:][:len(raw)] == raw
    marked = sp.check_output(['ar', 'p', a['copy'], m['name']])
    assert sha256(marked).hexdigest() == m['marked']
    _, _, idx, offset, size = next(x for x in symbols(raw) if x[:2] == (s['symbol'], 18))
    assert (m['file'], 0, idx, 0, m['tag']) in set(symbols(marked))
    _, _, section, base, _ = next(x for x in final if x[4] == m['tag'])
    assert (s['symbol'], 18, section, base+offset, size) in final and base+offset == s['address']


def out(**data):
    print(json.dumps(data), flush=True)


def command(*args, code=0, data=None):
    p = sp.run(list(map(str, args)), input=data, capture_output=True)
    assert p.returncode == code, (args, p.returncode, p.stderr[-400:])
    return p.stdout


for case, root, desc, sites, libs in [
        ('reserve', Path.cwd()/'tests/hbpp', 'hbpptest.hbp', [('hbpptest.prg',18,9)], ['hbpp','hbrtl','hbvm']),
        ('rtl6', d/'rtl6', 'rtl.hbp', [('alert.prg',57,21),('adir.prg',70,4)], ['hbrtl']),
        ('original', Path.cwd()/'utils/hbtest', 'hbtest.hbp',
         [('hbtest.prg',111,4),('hbtest.prg',112,59),('hbtest.prg',126,14),('rt_date.prg',58,11)],
         ['hbrtl','hbvm','hbrdd','hbpp'])]:
    if case == 'rtl6':
        root.mkdir()
        for file in ('alert.prg','adir.prg'):
            (root/file).write_bytes((Path('src/rtl')/file).read_bytes())
        (root/'driver.prg').write_text('PROCEDURE Main()\n   RETURN\n')
        (root/desc).write_text('driver.prg\nalert.prg\nadir.prg\n')
    state = d/(case+'-panel')
    args = [root, state, 'core']
    def q(*cmd, code=0):
        data = command(cli, '--project',root,'--state-dir',state,'--profile','core',*cmd,code=code)
        return json.loads(data) if not code else None

    q('init','--native-evidence','--hbp',desc,'--hbmk2',hb)
    summary = q('index')['summary']
    options = ['build-product','--all-units']
    for name in libs:
        options += ['--archive', 'lib'+name+'.a']
    built = q(*options)
    b = built['build']
    folder = Path(built['product']['path']).parent
    payload, inputs = json.loads((folder/'receipt.json').read_bytes())
    final = set(symbols((folder/'program').read_bytes()))
    slots = [s for u in payload['units'].values() for s in u['slots'].values()]
    selected = [s['selection'] for s in slots if s['selection']]
    archives = [s for s in selected if s.get('kind') == 'archive']
    distinct = {(x['archive']['path'],x['member']['offset'],x['symbol']):x for x in archives}
    for s in distinct.values():
        oracle(s, final)
    out(case=case, build=b, counts=[summary[k] for k in ('discovered','eligible','accepted','excluded')],
        slots=len(slots), direct=len(selected)-len(archives), archive=len(archives),
        unproved=len(slots)-len(selected), members=len({k[:2] for k in distinct}),
        definitions=len(distinct), libraries=Counter(Path(s['archive']['path']).name for s in archives),
        copies=sum(a['bytes'] for a in payload['commands']['observed-link']['mounts']),
        bytes=sum(f.stat().st_size for f in folder.rglob('*') if f.is_file()))
    def at(build, pos, code=0):
        return q('product-provider','--build',build,'--id' if len(pos)==1 else '--at',*pos,code=code)
    for pos in sites:
        page = at(b,pos)
        if pos[0]=='rt_date.prg' and page['observed'] != 1:
            out(case=case, position=pos, observed=page['observed'])
            continue
        r, = page['rows']
        s = r['product_selection']
        assert s and r['provider_source'] is None and r['first_missing']=='provider-source'
        for where in (pos,(r['id'],)):
            response = command(client,cli,*args,b,*where)
            assert json.loads(response) == page == at(b,where)
            guard = ['python3','-B',pkg/'product_guard.py',*args,b,*where]
            assert command(*guard,data=response).decode().strip() == r['id']
            command(*guard,data=json.dumps(dict(page, version=3)).encode(),code=1)
        out(case=case, position=pos, symbol=s['symbol'], library=Path(s['archive']['path']).name,
            member=s['member']['name'], offset=s['member']['offset'], slot=r['entry']['slot'],
            sha256=s['member']['sha256'], base=s['anchor']['value'], delta=s['definition']['value'],
            address=s['address'], client=2, guard=2)
    if case=='original':
        direct = ('hbtest.prg',147,4)
        assert at(b,direct)['rows'][0]['provider_source']['position']['line']==52
        old = q('build-product','--all-units')['build']
        first = at(b,sites[0])
        assert at(old,sites[0])['rows'][0]['decision']=='unknown'
        at(old,(first['rows'][0]['id'],),3)
        prior = json.loads(next(p for p in state.glob('*/product-*/receipt.json') if p.parent!=folder).read_bytes())[0]
        def direct_set(doc):
            return {(u['unit'],k,s['selection']['symbol'],s['selection']['address'])
                    for u in doc['units'].values() for k,s in u['slots'].items()
                    if s['selection'] and 'object' in s['selection']}
        assert direct_set(payload)==direct_set(prior) and len(direct_set(prior))==38
        for file in ('libhbrtl.a','archives.json','normal.d','program'):
            path=folder/file
            raw=path.read_bytes()
            try:
                path.write_bytes(raw+b'!')
                assert at(b,direct)['state']=='stale' and at(b,sites[0])['state']=='stale'
            finally:
                path.write_bytes(raw)
            assert at(b,sites[0])==first
        out(case='invalidation', stale=8, restored=4, crossed=1, direct_preserved=38)
        # Same path, different original in a private read-only namespace.
        src = first['rows'][0]['product_selection']['archive']['path']
        replacement = d/'changed.a'
        replacement.write_bytes(Path(src).read_bytes()+b'!')
        for pos in (direct,sites[0]):
            raw=command('bwrap','--ro-bind','/','/','--dev','/dev','--proc','/proc',
                        '--bind',d,d,'--ro-bind',replacement,src,cli,'--project',root,
                        '--state-dir',state,'--profile','core','product-provider','--build',b,'--at',*pos)
            assert json.loads(raw)['state']=='stale' and at(b,pos)['state']=='current'
        other=q(*options)
        assert other['build']!=b and other['product']['sha256']==built['product']['sha256']
        at(other['build'],(first['rows'][0]['id'],),3)
        assert at(other['build'],sites[0])['rows'][0]['id']!=first['rows'][0]['id']
        out(case='original-change', stale=2, restored=2, cross_v4=1)
        receipts = {row['id']:row for row in q('builds')['rows'] if row['kind']=='native'}
        assert set(receipts)=={old,b,other['build']}
        for identity, version in ((old,3),(b,4),(other['build'],4)):
            row, = q('builds','--id',identity,'--details')['rows']
            assert row['payload']['format']==version and row['state']=='historical_capture'
            assert row['id']==identity and not row['changed']
            q('uses','--build',identity,code=3)
        assert q('builds','--id','0'*64)['observed']==0
        assert q('builds','--id',b,'--offset','1')['rows']==[]
        extra = ('rt_file.prg',66,12)
        row, = at(b,extra)['rows']
        assert at(b,(row['id'],))['rows']==[row]
        out(case='mixed-history', listed=len(receipts), refused=3, position=extra,
            decision=row['decision'], symbol=row['entry']['elf_symbol']['name'],
            member=(row['product_selection'] or {}).get('member',{}).get('name'))
        extra = ('rt_misc.prg',101,14)
        row, = at(b,extra)['rows']
        assert at(b,(row['id'],))['rows']==[row]
        out(case='cardinality', absent=1, offset=1, position=extra, decision=row['decision'],
            symbol=row['entry']['elf_symbol']['name'],
            member=(row['product_selection'] or {}).get('member',{}).get('name'))


for path in ('utils/hbmk2/hbmk2.hbp', 'contrib/hbnetio/utils/hbnetio/hbnetio.hbp','utils/hbi18n/hbi18n.hbp',
             'tests/extend1.hbp','contrib/hbformat/utils/hbformat.hbp'):
    root=(Path.cwd()/path).parent
    state=d/'exclusions'
    q('init','--native-evidence','--hbp',Path(path).name,'--hbmk2',hb)
    idx=q('index')['summary']
    assert idx['eligible']==0 and idx['project_refusal']
    q('build-product','--all-units','--archive','libhbrtl.a',code=3)
    out(case=path, discovered=idx['discovered'], eligible=0)
