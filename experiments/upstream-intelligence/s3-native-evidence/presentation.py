"""Isolate each tool at a fresh state boundary. Do not normalize decisions."""
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import time

d, mode = Path(sys.argv[1]), sys.argv[2]
p = d/'p/lib/hbci/current'
s = Path(__file__).resolve().parent
state = d/('state-' + mode)
hits = d/('hits-' + mode)
os.environ['PANEL_HITS'] = str(hits)
root = Path.cwd()/'utils/hbtest'
prefix = [sys.executable, '-B', s/'boundary.py', p, mode, '--project', root,
          '--profile', 'core', '--state-dir', state]

def call(*args):
    proc = sp.run([*prefix, *args], capture_output=True, timeout=300)
    assert proc.returncode == 0, (args, proc.stderr[-800:])
    return json.loads(proc.stdout)

start = time.monotonic()
call('init','--native-evidence','--hbp','hbtest.hbp','--hbmk2',Path.cwd()/'bin/linux/gcc/hbmk2')
index = call('index')['summary']
assert index['accepted'] == index['eligible'] == 13, index
mid = time.monotonic()
build = call('build-product','--all-units')
then = time.monotonic()
page = call('product-provider','--build',build['build'],'--at','hbtest.prg','147','4')
row, = page['rows']
provider = row['provider_source']
assert row['decision'] == 'link-proven' and provider['position']['line'] == 52
assert provider['position']['file'] == str(root/'rt_hvm.prg') and provider['position']['column'] == 11
folder = Path(build['product']['path']).parent
doc = json.loads((folder/'receipt.json').read_bytes())[0]
objects = doc['commands']['observed-link']['objects']
assert len(objects) == 15 and doc['execution']['c'] == [str(root/'rt_miscc.c')]
def clean(value):
    return json.dumps(value, sort_keys=True).replace(str(folder),'$BUILD').replace(str(p.resolve()),'$PREFIX')
proof = [index, doc['execution']['command'], doc['execution']['c'], doc['commands'], doc['abi'],
         page['allocated'], page['control'], page['product'], row['site'], row['symbol'], row['entry'],
         row['product_selection'], provider['position'], provider['entry'], row['decision'], row['first_missing']]
signature = hashlib.sha256(clean(proof).encode()).hexdigest()
if mode in ('hbmk2','harbour'):
    assert hits.is_file() and hits.stat().st_size
if mode in ('objcopy','ld','gcc'):
    hits = d/('noise-' + mode)/'hits'
    assert hits.is_file() and hits.stat().st_size
result = dict(mode=mode, signature=signature, hits=len(hits.read_text().splitlines()) if hits.exists() else 0,
              times_ms=[round(1000*x) for x in (mid-start,then-mid,time.monotonic()-then)],
              bytes=sum(f.stat().st_size for f in folder.rglob('*') if f.is_file()),
              elf=page['product']['sha256'], selected=build['selected'])
print(json.dumps(result), flush=True)
(d/(mode+'.result')).write_text(json.dumps(result))
if mode != 'clean':
    assert signature == json.loads((d/'clean.result').read_bytes())['signature']
(d/(mode+'.page')).write_text(json.dumps(page))
