"""Complementary falsification of the archive edge without executing a binary."""
from pathlib import Path
import subprocess as sp
import json
import sys
import tempfile

sys.path.insert(0, str((Path(sys.argv[1])/'lib/hbci/current').resolve()))
import archive
import elf64

d = Path(tempfile.mkdtemp(dir='/tmp',prefix='hbci-ar-edge.'))


def run(*args):
    sp.run(args, cwd=d, check=True, capture_output=True)


def compile_c(stem, code, *flags):
    (d/stem).mkdir()
    (d/stem/'same.c').write_text(code)
    run('gcc','-c',*flags,stem+'/same.c','-o',stem+'/same.o')
    return stem+'/same.o'


a = compile_c('a','int one(void){return 1;}')
b = compile_c('b','int two(void){return 2;}')
caller = compile_c('main','int one(void),two(void); int main(void){return one()+two();}')
run('ar','rcs','both.a',a,b)
info, rows = archive.instrument(d/'both.a',d/'marks.a',d/'member')
assert [r['name'] for r in rows]==['same.o','same.o']
for file in ('both','marks'):
    run('gcc','-pie',caller,file+'.a','-o',file)
normal,_,alloc = elf64.read(d/'both',3)
marked,_,observed = elf64.read(d/'marks',3)
assert observed==alloc
candidates = archive.resolve([(info,rows)],marked,normal)
slots = {}
for name in ('one','two'):
    dst, = [s for s in marked if s['name']==name]
    slots[name] = dict(entry=dict(final=dst,elf_symbol=dict(name=name)),selection=None)
archive.join(dict(main=dict(slots=slots)), candidates)
claims = [slot['selection'] for slot in slots.values()]
assert len({s['member']['offset'] for s in claims})==2
for s in claims:
    # Both have the same STT_FILE and archive member names.
    header = s['member']['offset']
    size = int((d/'both.a').read_bytes()[header+48:header+58])
    obj = (d/'both.a').read_bytes()[header+60:header+60+size]
    assert obj == (d/({'one':a,'two':b}[s['symbol']])).read_bytes()
print(json.dumps(dict(case='same-name',offsets=[s['member']['offset'] for s in claims])))

run('ar','rcsT','thin.a',a,b)
(d/'bad.a').write_bytes((d/'both.a').read_bytes()[:-1])
for name in ('thin.a','bad.a'):
    try:
        list(archive.members((d/name).read_bytes()))
    except ValueError:
        print(json.dumps(dict(case=name,refused=True)))
    else:
        raise AssertionError(name)

func = compile_c('gc','int one(void){return 1;} int two(void){return 2;} int spare(void){return 3;}',
                 '-ffunction-sections')
run('ar','rcs','gc.a',func)
info, rows = archive.instrument(d/'gc.a',d/'sections.a',d/'member')
run('gcc','-pie',caller,'sections.a','-Wl,--gc-sections','-o','gc-product')
syms = elf64.read(d/'gc-product',3)[0]
names = {s['name'] for s in syms}
assert {'one','two'} <= names and 'spare' not in names and not rows
print(json.dumps(dict(case='gc',functions_present=2,discarded=1,marked=0)))
