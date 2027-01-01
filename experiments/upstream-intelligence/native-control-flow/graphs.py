"""Static evidence excerpts. Read the installed page, never parse PRGs."""
from pathlib import Path
import json
import subprocess
import sys

cli=Path(sys.argv[1])/'bin/hbci'
for unit,lines,options in [
    ('utils/hbtest/hbtest.prg',[140],['--hbp','utils/hbtest/hbtest.hbp']),
    ('src/rtl/browse.prg',[375,420],[])]:
    page=json.loads(subprocess.check_output([cli,'flow',unit,'--include','include','--all',*options]))
    for line in lines:
        row,=[g for g in page['rows'] if any(b['line']==line and b['pp_module']==str(Path(unit).resolve())
                                              for b in g['blocks'])]
        print(json.dumps(dict(unit=unit,generation=page['generation'],scope=row['scope'],name=row['name'],
                              blocks=[[b['start'],b['line'],b['end'],b['terminal'],
                                       [[e['handler'],e['request'],e['target']] for e in b['successors']]]
                                      for b in row['blocks']]),separators=(',',':')))
