"""Compile only, no application execution. Compare production of C and PPO."""
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter
from hashlib import sha256

area = Path(sys.argv[1]).resolve()
lab = Path(__file__).resolve().parent
src = Path('src/rtl/tgetlist.prg')
out = area/'static'
out.mkdir(exist_ok=True)
bad = out/'broken.prg'
bad.write_text('PROCEDURE Broken(\n')
edited = out/'leaf.prg'
report = {}
modes = ['core/reference/harbour','original','off','on']
for name, unit, options in [('default',src,['-w1']),('declarations',src,['-w3']),
                            ('classes',lab/'classes.prg',['-w3']),('invalid',bad,['-w3']),
                            ('edit',edited,['-w3'])]:
    group = report[name] = {}
    for mode in modes:
        cmd = [area/mode,unit,'-n','-q0','-gc0','-iinclude',f'-p{out}/',f'-o{out}/',*options]
        if name == 'edit':
            edited.write_bytes((lab/'leaf.prg').read_bytes())
            subprocess.run(cmd, check=True, capture_output=True)
        start = perf_counter()
        if name == 'edit':
            edited.write_bytes(b'\n'+edited.read_bytes())
        proc = subprocess.run(cmd, capture_output=True)
        ms = round(1000*(perf_counter()-start),3)
        events, diag = [], []
        for line in proc.stderr.splitlines(keepends=True):
            if line.startswith(b'12C '):
                events.append(line.decode().strip())
            else:
                diag.append(line)
        assert bool(proc.returncode) == (name == 'invalid')
        def digest(p):
            return sha256(p.read_bytes()).hexdigest()
        data = dict(source=digest(unit), code=proc.returncode, ms=ms,
                    diagnostics=(proc.stdout+b''.join(diag)).decode().replace(str(out),'$TMP'))
        if not proc.returncode:
            for suffix in ('ppo','c'):
                data[suffix] = digest(out/(unit.stem+'.'+suffix))
        group[mode] = data
        if mode == 'on':
            data['events'] = [e for e in events if 'GETREADVAR' in e or 'RESULT' in e]
        else:
            assert not events
    for field in set(group['original'])-{'ms'}:
        assert len({d[field] for d in group.values()}) == 1, (name,field,group)
assert not any(' member ' in e for e in report['default']['on']['events'])
assert any(e.startswith('12C member HBGETLIST GETREADVAR ') for e in report['declarations']['on']['events'])
print(json.dumps(report,indent=2))
