"""Counterfactual structured data, with plausible old diagnostics at the boundary."""
import json
from pathlib import Path
import subprocess as sp
import sys

d = Path(sys.argv[1])
release = d/'p/lib/hbci/current'
sys.path.insert(0, str(release.resolve()))
import cli
import elf64

q = ['--project',str(Path.cwd()/'utils/hbtest'),'--profile','core','--state-dir',str(d/'state-clean')]
control = json.loads((d/'clean.page').read_bytes())
r, = control['rows']
real, read = sp.run, elf64.read
args = cli.parser().parse_args(q + ['build-product','--all-units'])
def run(argv, **kw):
    result = real(argv, **kw)
    if Path(argv[0]).name=='hbmk2' and 'HBCI_EVENT' in kw['env']:
        target = Path(kw['env']['HBCI_EVENT']+'1')
        folder = target.parent
        event = json.loads(target.read_bytes())
        result.stdout = (f'hbmk2: C/C++ compiler command:\ngcc -c hbtest.c rt_hvm.c rt_miscc.c\n'
                         f'hbmk2: Linker command:\ngcc hbtest.o rt_hvm.o rt_miscc.o\n'
                         f'ld: {folder}/work/hbtest.o: reference to HB_FUN_MAIN_HVM\n'
                         f'ld: {folder}/work/rt_hvm.o: definition of HB_FUN_MAIN_HVM\n').encode()
        (folder/'link.map').write_text(f'Linker script and memory map\nLOAD {folder}/work/rt_hvm.o\n')
        if cut=='protocol':
            event[0]=99
            target.write_text(json.dumps(event))
        elif cut=='C':
            event[3]=[]
            target.write_text(json.dumps(event))
        elif cut=='job':
            target.unlink()
        elif cut=='command':
            (folder/'observed-link.json').unlink()
        elif cut=='dependencies':
            (folder/'ld.d').unlink()
    return result

def remove(path,kind):
    syms,rels,alloc = read(path,kind)
    if path.name=='program' and cut=='pointer':
        del rels[('',r['entry']['location'])]
    if path.name=='program' and cut=='definition':
        syms=[s for s in syms if s['name']!=r['product_selection']['symbol']]
    if path.name=='hbtest.o' and cut=='consumer':
        del rels[('.data.rel',r['entry']['relocation']['offset'])]
    return syms,rels,alloc

sp.run, elf64.read = run,remove
for cut in ('protocol','C','job','command','dependencies','pointer','definition','consumer','restore'):
    try:
        b=cli.run(args)
    except (OSError, ValueError) as exc:
        assert cut in ('protocol','C','job','command','dependencies'), (cut,exc)
        print(json.dumps(dict(cut=cut,refusal=type(exc).__name__)),flush=True)
        continue
    page = json.loads(real([d/'p/bin/hbci',*q,'product-provider','--build',b['build'],
                            '--at','hbtest.prg','147','4'],capture_output=True,check=True).stdout)
    item,=page['rows']
    assert item['site']==r['site'] and item['symbol']==r['symbol']
    if cut=='restore':
        assert item['decision']=='link-proven' and item['provider_source']['position']==r['provider_source']['position']
    else:
        assert cut in ('pointer','definition','consumer') and item['decision']=='unknown'
        assert not item['product_selection'] and not item['provider_source']
    print(json.dumps(dict(cut=cut,decision=item['decision'],gap=item['first_missing'])),flush=True)
