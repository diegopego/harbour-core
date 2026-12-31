"""N7 private RTL recipe. No claim about a Core product."""
from pathlib import Path
import json
import subprocess as sp
import sys

d=Path(sys.argv[1])
app=d/'rtl'
app.mkdir()
for name in ('browse.prg','browdb.prg','tbrowse.prg'):
    src=Path('src/rtl')/name
    (app/name).write_bytes(src.read_bytes())
    assert (app/name).read_bytes()==src.read_bytes()
(app/'start.prg').write_text('PROCEDURE Main()\n   RETURN\n')
(app/'app.hbp').write_text('start.prg\nbrowse.prg\nbrowdb.prg\ntbrowse.prg\n')

def q(*args):
    return json.loads(sp.check_output([d/'p/bin/hbci','--project',app,'--state-dir',d/'rtl-state',*args]))

q('init','--hbp','app.hbp','--native-evidence','--hbmk2',Path.cwd()/'bin/linux/gcc/hbmk2')
assert q('index')['summary']['accepted']==4
b=q('build-product','--all-units')['build']
for file, line, column, dest, target in [('browse.prg','82','12','browdb.prg',47),
                                         ('browdb.prg','49','21','tbrowse.prg',301)]:
    r,=q('product-provider','--build',b,'--at',file,line,column)['rows']
    p=r['provider_source']
    assert r['decision']=='link-proven' and Path(p['unit']).name==dest and p['position']['line']==target
    print(json.dumps(dict(case='private',file=file,line=line,dest=dest,target=target)))
