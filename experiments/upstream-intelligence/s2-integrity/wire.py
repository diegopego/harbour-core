"""Independent destructive tests of wire completeness and limits of authenticity."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess as sp
import sys

d = Path(sys.argv[1])
release = d/'current/lib/hbci/current'
sys.path.insert(0,str(release))
from guard import usable


def signed(page):
    obj = deepcopy(page)
    obj.pop('checksum',None)
    obj['checksum'] = sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
    return obj


def omissions(page, node):
    if isinstance(node,dict):
        for key in list(node):
            item = node.pop(key)
            yield int(usable(page)), int(usable(signed(page)))
            node[key] = item
            yield from omissions(page,item)
    elif isinstance(node,list):
        for item in node:
            yield from omissions(page,item)


for site in ('2-18','3-4','4-11','4-17','4-34','8-11','10-11'):
    original = json.loads((d/site).read_text())
    assert usable(original)
    measured = list(omissions(original, original))
    assert sum(x for x,y in measured) == 0 and usable(original)
    print(site,len(measured),'single omissions rejected, accepted after recomputation',sum(y for x,y in measured))
    assert not usable(json.loads((d/'orig'/site).read_text()))
for blob in [b'null',b'true',b'[]',b'{"rows":NaN}',b'\xff',b'['*2000+b']'*2000]:
    result = sp.run([sys.executable,release/'guard.py'],input=blob,capture_output=True)
    assert result.returncode == 1 and not result.stdout and not result.stderr
print('S1 pages rejected 7, malformed/non-pages 6')
row, = original['rows']
a,b = row['arguments']
a['formal'],b['formal'] = b['formal'],a['formal']
assert not usable(signed(original))
row['parameter_slots'].reverse()
assert usable(signed(original))
print('coordinated swap of both declarations and native slots with new checksum ACCEPTED')
