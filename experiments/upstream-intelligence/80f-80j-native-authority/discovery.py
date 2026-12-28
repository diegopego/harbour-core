"""Scripted installed check, distinct from independent discovery."""
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

area = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parents[3]
cli = area/'install/bin/hbci'
state = area/'state'
unit = 'utils/hbi18n/hbi18n.prg'
cmd = [cli,'--project',root,'--state-dir',state,'--profile','intl']


def ask(*args):
    return json.loads(subprocess.check_output([*cmd,*args]))


ask('init','--hbp','utils/hbi18n/hbi18n.hbp','--hbmk2',root/'bin/linux/gcc/hbmk2')
assert ask('index')['summary']['accepted'] == ask('update')['summary']['reused'] == 1
name = 'hb_FNameExtSetDef'
samples = []
for argv in ([*cmd,'audit','--unit',unit,'--name',name],
             [area/'client',cli,root,state,'intl','audit',unit,name]):
    start = perf_counter()
    raw = subprocess.check_output(argv)
    page = json.loads(raw)
    samples.append([round(1000*(perf_counter()-start),3),len(raw),page['rows'],page['gaps']])
assert samples[0][2:] == samples[1][2:]
assert [r['line'] for r in page['rows']] == [301,318,337], page
assert page['state'] == 'current'
print(json.dumps(dict(rows=[[r['line'],r['anchor']['caller']] for r in page['rows']],
                      gaps=page['gaps'],cost=[s[:2] for s in samples])))
