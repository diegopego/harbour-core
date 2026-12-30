"""Keep the historical assertions and collect only compact observations."""
from pathlib import Path
import json, re, subprocess, sys
s=Path(__file__).resolve().parent
d=Path(sys.argv[1])
out=d/'summary'
out.mkdir(exist_ok=True)
def read(file):
    return json.loads((d/file).read_text())
def save(file,value):
    (out/file).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
(d/'blind.json').write_bytes((d/'challenge.json').read_bytes())
subprocess.run([sys.executable,s.parent/'native-call-relations/evidence.py',d,d/'full'],check=True)
checks=read('full/checks.json')
assert checks['scale']=={'m19':62,'rtl':74,'core':112}
assert checks['projects']==74 and checks['batch']['eligible']==checks['batch']['accepted']==226
assert len(checks['adoption'])==1 and 'GetReadVar' in checks['adoption'][0]
save('checks.json',checks)
save('abis.json',read('abis.json'))
save('removal.json',read('removal.json'))
cost=read('cost.json')
save('cost.json',dict(summary=cost['summary'],manifest=cost['manifest']))
save('calls.json',{file:{k:v[k] for k in ('product','seed','boundaries','changes','tamper','swap','source')}
                  for file in ('new','challenge') for v in [read(file+'.json')]})
save('multi.json',{k:dict(units=v['replayed'],plans=v['plans'],
                          main=len(v['main.prg']['candidates']),middle=len(v['middle.prg']['candidates']),
                          executable=v.get('executable')) for k,v in read('multi.json').items() if k!='sources'})
for file in ['after.txt','installation.log','lifetime.log','faults.log','gate.log','loop.log','extra.log']:
    text=(d/file).read_text()
    text=re.sub(r" +$", "", text, flags=re.M)
    assert text
    (out/file).write_text(re.sub(r'/tmp/hbci-r1\.[^/]+/', '$R1/',text.replace(str(d),'$D')))
print(out)
