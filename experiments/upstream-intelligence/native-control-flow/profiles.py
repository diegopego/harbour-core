"""Derivatives of hbtest.prg 126–145, 157–164 and 240. Never run the PRG."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
from types import SimpleNamespace

d=Path(sys.argv[1])
cli=d/'p/bin/hbci'
sys.path.insert(0,str(d/'p/lib/hbci/current'))
import flow
ch=d/'switch.ch'
src=d/'variants.prg'
src.write_text('''#include "switch.ch"
PROCEDURE Main( x )
#ifdef EARLY
   IF COND
      RETURN
   ENDIF
#endif
   ? x
   RETURN
''')
last=None
for profile,options in [('pp-off',''),('runtime','#define EARLY\n#define COND x'),
                        ('constant','#define EARLY\n#define COND .T.')]:
    ch.write_text(options+'\n')
    args=[cli,'flow',src,'--include','include']
    result=sp.run([*args,'--all','--details'],capture_output=True)
    if result.returncode:
        print(json.dumps(dict(profile=profile,status=result.returncode)))
        continue
    page=json.loads(result.stdout)
    g,=[row for row in page['rows'] if not row['module']]
    if last:
        assert sp.run([*args,'--id',last],capture_output=True).returncode==3
    last=g['entry']
    with tempfile.TemporaryDirectory(dir=d) as area:
        events,gen,_,_=flow.collect(SimpleNamespace(unit=src,include=Path('include'),hbp=None,
                                                  profile='default'),Path(area))
        assert gen==page['generation']
        after,=[s for s in flow.read_graphs(events)[1::2] if not s['module']]
        second=flow.blocks(after,"second-phase-"+gen)
    print(json.dumps(dict(profile=profile, later_decisions=sum(len(b['successors'])>1 for b in second),
                          later_exits=sum(b['terminal'] for b in second), decisions=g['decisions'],exits=len(g['exits']),
                          lines=[b['line'] for b in g['blocks'] if b['line']])))
