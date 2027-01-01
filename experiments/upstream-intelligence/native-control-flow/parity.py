"""Compare bytes, never interpret diagnostic text. No PRG execution."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

d=Path(sys.argv[1])
build=d/'p/lib/hbci/current/build'
for case,src,flags in [
    ('hbtest',Path('utils/hbtest/hbtest.prg').resolve(),['-n2','-q0','-w3','-es2','-kmo']),
    ('browse',Path('src/rtl/browse.prg').resolve(),['-n1','-q0','-w3','-es2','-kmo','-i-','-gc3']),
    ('warning',d/'warning.prg',['-n1','-w3','-q0']),
    ('error',d/'error.prg',['-n1','-w3','-q0'])]:
    # Derive an unused local and an unclosed IF from Main.
    if case in ('warning','error'):
        src.write_text('PROCEDURE Main()\n   '+('LOCAL x' if case=='warning' else 'IF .T.')+'\n   RETURN\n')
    controls=[]
    times=[]
    for i,role in enumerate(('reference','observed','observed')):
        area=d/f'parity-{case}-{i}'
        area.mkdir()
        env=dict(PATH=os.defpath,TMPDIR=str(area),LC_ALL='C',TZ='UTC',SOURCE_DATE_EPOCH='1798067640')
        if i==2:
            env.update(HBCI_FLOW=str(area/'graph'),UP18B_RUN='a'*32,UP18B_EVENTS=str(area/'abi'))
        start=perf_counter()
        proc=subprocess.run([build/role/'harbour',src,*flags,'-i'+str(Path('include').resolve()),'-p+','-p'+str(area)+'/'],
                            cwd=area,env=env,capture_output=True)
        times.append(round(1000*(perf_counter()-start),2))
        files={p.name:p.read_bytes() for p in area.iterdir() if p.name not in ('abi','graph')}
        controls.append((proc.returncode,files,proc.stdout,proc.stderr))
    assert controls[0]==controls[1]==controls[2],case
    assert (proc.returncode!=0)==(case=='error')
    if case!='error':
        assert files and (area/'graph').stat().st_size>0
    print(json.dumps(dict(case=case,ms=times,status=proc.returncode,bytes=sum(map(len,files.values())),
                          stdout=len(proc.stdout),stderr=len(proc.stderr),equal=True)))
