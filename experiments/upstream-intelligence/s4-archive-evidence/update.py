"""Independent costs and update on the private RTL6 recipe. No application execution."""
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
from time import monotonic

prefix = Path(sys.argv[1]).resolve()
d = Path(tempfile.mkdtemp(dir='/tmp',prefix='hbci-update.'))
root = d/'app'
root.mkdir()
for name in ('alert.prg','adir.prg'):
    (root/name).write_bytes((Path('src/rtl')/name).read_bytes())
(root/'driver.prg').write_text('PROCEDURE Main()\n   RETURN\n')
(root/'rtl.hbp').write_text('driver.prg\nalert.prg\nadir.prg\n')
cli = [prefix/'bin/hbci','--project',root,'--state-dir',d/'state','--profile','private']
cost = []


def call(*args, code=0):
    start = monotonic()
    run = subprocess.run([*cli,*args],capture_output=True)
    cost.append(dict(command=args[0],ms=round(1000*(monotonic()-start)),bytes=len(run.stdout)))
    assert run.returncode==code, (args[0],run.returncode)
    return json.loads(run.stdout) if code==0 else None


call('init','--native-evidence','--hbp','rtl.hbp','--hbmk2',Path.cwd()/'bin/linux/gcc/hbmk2')
assert call('index')['summary']['accepted']==3
build = ['build-product','--all-units','--archive','libhbrtl.a']
first = call(*build)['build']
point = ['--at','alert.prg','57','21']
query = ['product-provider','--build',first]
r, = call(*query,*point)['rows']
assert r['product_selection']['member']['name']=='colorind.o'
for _ in range(3):
    assert call(*query,'--id',r['id'])['rows']==[r]
with (root/'alert.prg').open('a') as f:
    f.write('\n// private update\n')
stale = call(*query,*point)
assert stale['state']=='stale' and not stale['rows']
summary = call('update')['summary']
second = call(*build)['build']
assert first!=second
query = ['product-provider','--build',second]
call(*query,'--id',r['id'],code=3)
fresh, = call(*query,*point)['rows']
assert fresh['id']!=r['id'] and fresh['product_selection']['member']==r['product_selection']['member']
print(json.dumps(dict(accepted=summary['accepted'], reused=summary['reused'],
                      stale=stale['state'],new_id=True,measurements=cost,
                      max_child_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)))
