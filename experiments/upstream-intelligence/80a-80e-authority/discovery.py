"""Scripted check only. Never give this file to the discovery participant."""
import json
from pathlib import Path
import subprocess
import sys

state, cli, client = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parents[3]
cmd = [cli,'--project',root,'--state-dir',state,'--profile','intl']
subprocess.check_output([*cmd,'update'])
unit = 'utils/hbi18n/hbi18n.prg'
name = 'hb_FNameSplit'
a = json.loads(subprocess.check_output([*cmd,'audit','--unit',unit,'--name',name]))
b = json.loads(subprocess.check_output([client,cli,root,state,'intl','audit',unit,name]))
assert a['state']=='current' and a['rows']==b['rows'] and a['gaps']==b['gaps']
assert [r['line'] for r in a['rows']]==[126,272], a
print(json.dumps(dict(rows=[[r['line'],r['anchor']['caller']] for r in a['rows']],gaps=a['gaps'])))
