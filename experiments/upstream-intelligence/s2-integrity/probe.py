"""Black-box acceptance measured only by stdout, status and diagnostics."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

d = Path(sys.argv[1])
old = sys.argv[2] == 'before'
guard = d/'current/lib/hbci/current/guard.py'


def page(site):
    return json.loads((d/site).read_text())


def check(label, obj, expected=False):
    payload = json.dumps(obj).encode() if not isinstance(obj, bytes) else obj
    p = subprocess.run([sys.executable, guard], input=payload, capture_output=True)
    state = ('traceback' if p.stderr else 'reject' if p.returncode == 1 and not p.stdout
             else 'accept' if not p.returncode and p.stdout.strip() else 'empty-success')
    print(label, state)
    if not old and not expected and isinstance(obj, dict):
        from hashlib import sha256
        data = {k:v for k,v in obj.items() if k != "checksum"}
        obj["checksum"] = sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
        again = subprocess.run([sys.executable, guard], input=json.dumps(obj).encode(), capture_output=True)
        assert again.returncode == 1 and not (again.stdout or again.stderr), label
    if expected:
        assert state == 'accept' and p.stdout.decode().strip() == obj['rows'][0]['id']
    elif not old or label == 'missing-receiver':
        assert state == 'reject'
    elif label == 'invalid':
        assert state == 'accept'


raw = page('2-18')
for site, role in zip(('2-18','3-4','4-11','4-17','4-34','8-11','10-11'),
                      ('assigned','discard','left','argument','right','return','return'), strict=True):
    obj = deepcopy(page(site))
    row, = obj['rows']
    assert ([c['role'] for c in row['consumers']] or [row['result_use']]) == [role]
    check(site+'-'+role, obj, True)
cut = deepcopy(raw)
cut['rows'][0]['consumers'][0]['receivers'] = []
check('missing-receiver', cut)
broken = deepcopy(cut)
broken['rows'][0]['consumers'][0]['role'] = 'invalid'
check('invalid', broken)
for path, value in [
    ('consumers.0.role','future'), ('result_use','future'), ('consumers.0.position',2),
    ('consumers.0.first_missing','receiver-expression'), ('consumers.0.receivers.0.role','left'),
    ('consumers.0.evidence',None), ('id',''), ('provider.id',''), ('arguments.0.position',True),
    ('arguments.0.first_missing','fixed-parameter-witness'), ('arguments.0.expression.id',''),
    ('arguments.0.formal.id',123), ('emissions.0.count',2), ('emissions.0.use','discard'),
    ('inputs.0.position',2), ('returns.0.evidence','future'), ('transport',16),
    ('first_missing.receiver','receiver-expression'), ('first_missing.value',None),
    ('@observed',True), ('@rows',{}), ('@diagnostics',[{}]), ('@summary.accepted',0),
    ('@next_offset',1), ('@first_missing','unknown'), ('@state','stale')]:
    obj = deepcopy(raw)
    target = obj if path.startswith('@') else obj['rows'][0]
    *keys, last = path.lstrip('@').split('.')
    for k in keys:
        target = target[int(k) if k.isdigit() else k]
    target[last] = value
    check(path, obj)
for key in ('consumers','arguments','returns','emissions'):
    obj = deepcopy(raw)
    obj['rows'][0][key] *= 2
    check('duplicate-'+key, obj)
for key in ('id','first_missing','arguments','provider','result_use'):
    obj = deepcopy(raw)
    del obj['rows'][0][key]
    check('omit-'+key, obj)
obj = page('10-11')
a,b = obj['rows'][0]['arguments']
a['formal'],b['formal'] = b['formal'],a['formal']
check('formal-swap', obj)
check('malformed', b'{')
check('duplicate-key', b'{"observed":2,'+json.dumps(raw).encode()[1:])
