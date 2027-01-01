"""Numerical comparison of machine-readable campaign outputs, outside the package."""
from collections import Counter
from pathlib import Path
import json
import sys

s4, n7, n6 = map(Path,sys.argv[1:])
s3 = Path('experiments/upstream-intelligence/s3-native-evidence')
expected = json.loads((s3/'regression.json').read_bytes())
checks = json.loads((n6/'summary/checks.json').read_bytes())
ref = expected['historical']
previous = {k:checks[k] for k in ('projects','repeatable','batch','historical','scale','n2c','parity','adoption')}
previous['n1'] = {k:checks['n1'][k] for k in ref['n1']}
previous['n2b'] = len(checks['n2b'])


def rows(path):
    return [json.loads(s) for s in path.read_bytes().splitlines()]


for key, path in [('n6',n6/'results.jsonl'),('n7',n7/'single.jsonl')]:
    records = rows(path)
    totals = dict(sites=dict(Counter(r['case'] for r in records if 'at' in r)))
    if key=='n6':
        for field in ('cuts','restored'):
            totals[field] = sum(r[field] for r in records if field in r)
    else:
        totals['builds'] = sum('links' in r for r in records)
    previous[key] = totals

for key, observed in previous.items():
    assert observed==ref[key], (key,observed,ref[key])
current = {}
n3 = json.loads((s4/'n3.json').read_bytes())
current['n3'] = {name:[len(v['rows']),sum(r['edits'] for r in v['rows'])] for name,v in n3.items()}
n4 = json.loads((s4/'n4.json').read_bytes())
current['n4'] = {name:n4[name]['replayed'] for name in expected['current']['n4']}
for key,value in current.items():
    assert value==expected['current'][key], (key,value)
current['signatures'] = dict(Counter(r['signature'] for r in rows(s4/'presentation.jsonl')))
assert list(current['signatures'].values())==[7]
print(json.dumps(dict(current=current,historical=previous),indent=2,ensure_ascii=False))
