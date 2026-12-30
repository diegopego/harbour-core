"""Compact evidence outside every release. Preserve failures as failures."""
from pathlib import Path
import json
import sys

d = Path(sys.argv[1])
out = d/'summary'
lab = Path('experiments/upstream-intelligence')
assert json.loads((out/'abis.json').read_text()) == json.loads((lab/'s1-integrity/results/abis.json').read_text())
assert (d/'after-probe').read_text().count(' reject\n') == 40
assert (d/'after-probe').read_text().count(' accept\n') == 7
assert len((d/'drift.log').read_text().splitlines()) == 11
assert len((d/'owners.log').read_text().splitlines()) == 15
text = []
for name in ['after-probe','wire.log','drift.log','owners.log','sites.log','challenge-s2.log',
             'fresh-s2.log','editor.log','catalog.log']:
    text += [name, (d/name).read_text().strip(), '']
for name, phrase in [('regression','line 193'),('runtime_link','line 139'),('parity',"AssertionError: ('real-gc0'")]:
    lines = (d/(name+'.log')).read_text().splitlines()
    assert any(phrase in line for line in lines)
    text += [name,phrase,lines[-1].split(':')[0]]
(out/'s2.txt').write_text('\n'.join(text)+'\n')
print('Parcial. Falhas históricas em operacional, runtime_link e real-gc0. Adoção 11/12.')
