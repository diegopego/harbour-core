"""Common 8B sources, independent direct PRG audit, alternating processes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter

area, before, after = map(Path,sys.argv[1:])
lab = Path(__file__).resolve().parent.parent
src = area/'work'
src.mkdir(parents=True)
files = ['main.prg','middle.prg','leaf.prg','independent.prg']
for name in [*files,'profile.ch']:
    suite = '56-60-values' if name in files[:3] else '60a-60e-architecture'
    shutil.copyfile(lab/suite/'fixtures'/name,src/name)
outputs = {}
commands = {}
for tag, prefix in [('base',before),('final',after)]:
    state = area/tag
    cmd = [prefix/'bin/hbci','--project',src,'--profile','bench','--state-dir',state]
    subprocess.check_output([*cmd,'init','--mode','0','-D','HBMK_HAS_APP=1',
                             *(arg for f in files for arg in ('--file',f))])
    cold = json.loads(subprocess.check_output([*cmd,'index']))
    warm = json.loads(subprocess.check_output([*cmd,'update']))
    assert cold['summary']['collected']==warm['summary']['reused']==4
    outputs[tag]=dict(cold=cold['update_ms'],warm=warm['update_ms'],samples=[],
                      disk=sum(f.stat().st_size for f in state.rglob('*') if f.is_file()))
    commands[tag] = [*cmd,'audit','--unit','independent.prg','--name','Helper']
stats = area/'rss'
for n in range(100):
    for tag in list(commands)[::1 if n%2 else -1]:
        start = perf_counter()
        raw = subprocess.check_output(['/usr/bin/time','-f','%M','-o',stats,*commands[tag]])
        ms = round(1000*(perf_counter()-start),3)
        reply = json.loads(raw)
        assert [r['line'] for r in reply['rows']] == [4,5]
        outputs[tag]['samples'].append([ms,len(raw),int(stats.read_text()),reply['composition_ms']])
for data in outputs.values():
    data['ms'] = {n:round(sum(x[0] for x in data['samples'][:n]),3) for n in (0,1,10,100)}
print(json.dumps(outputs))
