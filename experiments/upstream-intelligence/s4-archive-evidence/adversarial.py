"""Isolate the ELF edge. Adversarial fixtures, no corresponding original assumed."""
from pathlib import Path
import subprocess as sp
import sys
import json

d = Path(sys.argv[1])
sys.path.insert(0, str((d/'p/lib/hbci/current').resolve()))
import archive
import elf64

lab = d/'adversarial'
lab.mkdir()


def run(*argv):
    sp.run(argv, cwd=lab, check=True, capture_output=True)


def obj(name, body):
    (lab/(name+'.c')).write_text(body)
    run('gcc','-fPIC','-c',name+'.c')


obj('caller','extern int pick(void); int main(void){return pick();}')
obj('both','extern int pick(void),need(void); int main(void){return pick()+need();}')
obj('leaf','int pick(void){return 123;}')
obj('other','__attribute__((weak)) int pick(void){return 90;} int need(void){return 3;}')
obj('alias','int real(void){return 55;} extern int pick(void) __attribute__((alias("real")));')
run('gcc','-shared','leaf.o','-o','dynamic.so')
for name, member in [('left','leaf'),('right','leaf'),('weak','other'),('alias','alias')]:
    run('ar','rcs',name+'.a',member+'.o')
assert (lab/'left.a').read_bytes()==(lab/'right.a').read_bytes()


def trial(name, names, expected, both=False, dynamic=False):
    libs = [lab/(n+'.a') for n in names]
    observed = [archive.instrument(p,p.with_suffix('.marked.a'),lab/'scratch') for p in libs]
    args = ['gcc','-pie','both.o' if both else 'caller.o']
    if dynamic:
        args.append('./dynamic.so')
    run(*args,*libs,'-o','base')
    run(*args,*(a['copy'] for a,_ in observed),'-o','product')
    base,_,sections = elf64.read(lab/'base',3)
    final,_,result = elf64.read(lab/'product',3)
    assert result==sections
    dst, = [s for s in final if s['name']=='pick']
    entry = dict(elf_symbol=dict(name='pick'))
    if dst['bind']==1 and dst['section']=='.text':
        entry['final']=dst
    def select(symbols):
        slot = dict(entry=entry,selection=None)
        archive.join({'u':dict(slots={'s':slot})},archive.resolve(observed,symbols,base))
        return slot['selection'], slot['archive_candidates']
    claim, candidates = select(final)
    assert (Path(claim['archive']['path']).stem if claim else None)==expected
    if both:
        assert len(candidates)==2 and all(c['extracted'] for c in candidates)
        assert any(c['definition']['bind']==2 for c in candidates)
    if dynamic:
        assert dst['index']==0
    if claim:
        assert select([s for s in final if s!=claim['anchor']])[0] is None
        assert select(final)[0]==claim
    print(json.dumps(dict(case=name, selected=expected, available=len(candidates),
                          extracted=sum(bool(c['extracted']) for c in candidates))))


trial('twins',['left','right'],'left')
trial('reverse',['right','left'],'right')
trial('other-symbol',['left','weak'],'left',both=True)
trial('weak-only',['weak'],None)
trial('dynamic',['left'],None,dynamic=True)
trial('alias',['alias'],None)
