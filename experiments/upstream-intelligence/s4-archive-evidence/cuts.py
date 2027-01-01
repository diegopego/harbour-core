"""Remove individual witnesses upstream of receipt creation."""
from pathlib import Path
import json
import subprocess as sp
import sys

d = Path(sys.argv[1])
sys.path.insert(0, str((d/'p/lib/hbci/current').resolve()))
import cli
import elf64

q = ['--project',str(Path.cwd()/'utils/hbtest'),'--profile','core','--state-dir',str(d/'state-clean')]
args = cli.parser().parse_args(q+['build-product','--all-units','--archive','libhbrtl.a'])
control = json.loads((d/'clean.page').read_bytes())['rows'][0]
tag = control['product_selection']['member']['tag']
read, run = elf64.read, sp.run


def disturb(argv, **kw):
    proc = run(argv, **kw)
    env = kw.get('env', {})
    if Path(argv[0]).name == 'hbmk2' and 'HBCI_EVENT' in env:
        folder = Path(env['HBCI_EVENT']).parent
        proc.stdout = b'ld: libhbrtl.a(console.o): definition of HB_FUN_OUTSTD\n'
        (folder/'link.map').write_bytes(b'LOAD libhbrtl.a(console.o)\n')
        if cut == 'event':
            (folder/'event1').unlink()
        if cut == 'mount':
            path = folder/'observed-link.json'
            cmd = json.loads(path.read_bytes())
            cmd['mounts'] = []
            path.write_text(json.dumps(cmd))
        if cut == 'deps':
            (folder/'normal.d').unlink()
    return proc


def project(path, kind):
    syms, rels, alloc = read(path, kind)
    if path.name == 'program':
        if cut == 'marker':
            syms = [s for s in syms if s['size'] != tag]
        if cut == 'shift':
            next(s for s in syms if s['size']==tag)['value'] += 1
        if cut == 'pointer':
            del rels['',control['entry']['location']]
        if cut == 'allocation':
            del alloc['.text']
    return syms, rels, alloc


sp.run, elf64.read = disturb, project
for cut in ('event','mount','deps','allocation','pointer','shift','marker','restore'):
    try:
        result = cli.run(args)
    except (ValueError, OSError) as exc:
        assert cut in ('event','mount','deps','allocation'), (cut, exc)
        print(json.dumps(dict(cut=cut,refused=type(exc).__name__)),flush=True)
        continue
    def site(line):
        page = run([d/'p/bin/hbci',*q,'product-provider','--build',result['build'],
                    '--at','hbtest.prg',str(line),'4'],check=True,capture_output=True)
        return json.loads(page.stdout)['rows'][0]
    row = site(111)
    assert site(147)['provider_source']['position']['line']==52
    if cut=='restore':
        assert row['product_selection']['member']==control['product_selection']['member']
    else:
        assert cut in ('pointer','shift','marker') and row['decision']=='unknown'
        assert row['archive_candidates'] and row['product_selection'] is None
    print(json.dumps(dict(cut=cut, decision=row['decision'], gap=row['first_missing'],
                          extracted=row['archive_candidates'][0]['extracted'])),flush=True)
