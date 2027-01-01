"""File universe only. Membership must be accepted by the live hbmk2 event."""
import json
from pathlib import Path
import subprocess as sp
import sys
from time import monotonic

cli = Path(sys.argv[1])/'bin/hbci'
for unit in sorted(Path('utils/hbtest').glob('*.prg')):
    start = monotonic()
    result = sp.run([cli,'flow',unit,'--include','include','--hbp',unit.parent/'hbtest.hbp',
                     '--all'],capture_output=True)
    row = dict(unit=unit.name,status=result.returncode,ms=round(1000*(monotonic()-start)))
    if not result.returncode:
        page = json.loads(result.stdout)
        scopes = page['rows']
        assert page['origin']=='hbmk2_replay' and scopes
        row.update(scopes=len(scopes),modules=sum(g['module'] for g in scopes),
                   anonymous=sum(g['block'] for g in scopes),
                   decisions=sum(g['decisions'] for g in scopes),
                   edges=sum(g['edges'] for g in scopes),
                   boundaries=sum(len(g['boundaries']) for g in scopes),
                   terminals=sum(len(g['exits']) for g in scopes),
                   unmapped=sum(bool(b['line'] and not b['pp_module']) for g in scopes for b in g['blocks']))
    print(json.dumps(row),flush=True)
