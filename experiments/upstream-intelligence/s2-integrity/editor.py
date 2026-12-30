"""Two real sites with one static provider. Original files remain read only."""
from pathlib import Path
import sys
import subprocess as sp
import json

d = Path(sys.argv[1])
p = d/sys.argv[2]
unit = 'src/rtl/teditor.prg'
cmd = [p/'bin/hbci','--project',Path.cwd(),'--state-dir',p.parent/'editor-state','--profile','editor']
def query(*args):
    return json.loads(sp.check_output(cmd+list(args)))
query('init','--file',unit,'-I',Path.cwd()/'include','--replace')
assert query('index')['summary']['accepted'] == 1
seen = []
for line,col,role in [(444,32,'right'),(482,45,'argument')]:
    page = query('call-relations','--at',unit,str(line),str(col))
    row, = page['rows']
    result = sp.run([sys.executable,p/'lib/hbci/current/guard.py'],input=json.dumps(page).encode(),capture_output=True)
    print(unit,line,col,row['provider']['name'],[a['formal']['name'] if a['formal'] else None for a in row['arguments']],
          [c['role'] for c in row['consumers']],[r['keyword']['line'] for r in row['returns']],row['first_missing'],result.returncode)
    assert row['provider']['position']['line'] == 757 and row['provider']['name'] == 'TABCOUNT'
    assert [r['keyword']['line'] for r in row['returns']] == [758]
    if [c["role"] for c in row["consumers"]] != [role]:
        print("missing expected",role)
        assert line == 444 and row["consumers"] == [] and row["first_missing"]["consumer"] == "consumer-expression"
        assert result.returncode == 1 and not result.stdout
    else:
        assert result.returncode == 0 and result.stdout.strip().decode() == row["id"]
    assert [a["formal"]["name"] for a in row["arguments"]] == ["NTABWIDTH","NCOL"]
    seen.append(row)
assert seen[0]['id'] != seen[1]['id'] and seen[0]['provider'] == seen[1]['provider']
