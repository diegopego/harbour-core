from check import *
vs=['174ee0ec','d1e81515','b7776511','c8f9aa4d']
for j in range(12):
    for v in vs[j%4:]+vs[:j%4]:
        for k in ['plain','chr']:
            cmd=[D/('i'+v)/'bin/hbci','--project',D/'units'/k,'--state-dir',D/('state'+v),'--profile','r4','rename-preview','--at',k+'.prg','1','13','--to','TargetLong']
            t=time.monotonic()
            p=sp.run(cmd,capture_output=True)
            ms=1000*(time.monotonic()-t)
            a=json.loads(p.stdout)
            print(j,v,k,round(ms,2),a['decision'],flush=True)
