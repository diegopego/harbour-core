"""Independent compiler parity, transport loss and ABI rejection."""
import sys
import uuid
from pathlib import Path
import json

d, prefix, lab = map(lambda x: Path(x).resolve(),sys.argv[1:])
p=prefix/'lib/hbci/current'
sys.path.insert(0,str(p))
from live import invoke,recipe
from transport import decode,Rejected,checksum

d.mkdir()
for source in (Path.cwd()/'src/rtl/tgetlist.prg',lab/'control.prg'):
    for w in (1,3):
        cfg=recipe(d,source,[Path.cwd()/'include'],[],0,installation=p,cwd=Path.cwd())
        cfg['warnings']=w
        run=uuid.uuid4().hex
        stream=d/(source.stem+str(w)+'.tsv')
        times=[]
        for mode in ('reference','off','on'):
            binary=p/'build'/('reference' if mode=='reference' else 'observed')/'harbour'
            out=d/(stream.stem+mode)
            proc,products,_,ms=invoke(cfg,binary,out,run if mode=='on' else None,stream)
            times.append(ms)
            assert proc.returncode==0
            observed=(products,proc.stdout,proc.stderr)
            if mode=='reference':
                expected=observed
            assert observed==expected
        raw=stream.read_bytes()
        decode(raw,run,cfg,0)
        lines=raw.splitlines(keepends=True)
        def sealed(records):
            data=b''.join(records)
            return data+f'end\t{len(records)}\t{checksum(data)}\t0\n'.encode()
        trials=[raw[:-8],sealed([lines[0].replace(b'\t16\t',b'\t15\t'),*lines[1:-1]])]
        for event in (b'matched-input',b'send',b'send-input',b'member'):
            if w==1 and event==b'member':
                continue
            i=next(i for i,l in enumerate(lines) if l.startswith(event+b'\t'))
            trials.append(sealed(lines[:i]+lines[i+1:-1]))
        for payload in trials:
            try:
                decode(payload,run,cfg,0)
                raise AssertionError('loss accepted')
            except Rejected:
                pass
        print(source.name,w,'ms',times,'bytes',len(raw),'rejected',len(trials))
