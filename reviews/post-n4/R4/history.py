from check import *
H=Path('experiments/upstream-intelligence/native-expressions/results')
def sha(b):return hashlib.sha256(b).hexdigest()
def oracle(s,b):
    lines=b.splitlines(keepends=True)
    def entry(name,decl,uses,param=False):
        name=name.encode()
        sites=[]
        for n,roles in [(decl,['PARAMETER' if param else 'LOCAL']),*uses]:
            line=lines[n-1]
            start=sum(map(len,lines[:n-1]))
            i=0
            for r in roles:
                i=line.index(name,i)
                sites.append([start+i,start+i+len(name),r])
                i+=len(name)
        return sites
    def item(name,n,spec):
        uses=[]
        for tok in spec.split():
            num,*roles=tok.split('/')
            uses.append((int(num),roles or ['R']))
        return entry(name,n,uses,n in ([28,85] if s=='alert' else [49] if s=='adir' else []))
    if s=='savebuff':
        for n,spec in [(49,[(51,'R'),(52,'RR')]),(54,[(56,'R'),(57,'R')]),(59,[(62,'R')])]:
            for name in ['cSaveScreen','nPos']:yield entry(name,n,spec,True)
    if s=='readkey':
        yield item('nKey',51,'53/W 54/W 55/W 56/W 57/W 58/W 59/W 60/W 61/W 62/W 64/R/W 70/RW 73')
    if s=='adir':
        yield item('cFileMask',49,'64 70 73/W 96')
        fields=['Name','Size','Date','Time','Attr']
        for i,f in enumerate(fields):
            yield item('a'+f,49,f'{78+3*i} {79+3*i} '+('96 ' if i==4 else '')+str(104+3*i))
        yield item('aDir',51,'96/W 97 101')
        yield item('nDirLen',52,'97/W 99 121')
        yield item('nDirPos',53,'99/RW 101 103 104 106 107 109 110 112 113 115 116')
        for i,f in enumerate(fields): yield item('n'+f+'Len',55,f'{79+3*i}/W {103+3*i}/R/R')
        yield item('aFileInfo',57,'101/W 104 107 110 113 116')
        for i,f in enumerate(['Dir','Name','Ext']):yield item('c'+f,59+i,'70/A '+('72' if not i else '73'))
    if s=='alert':
        for row in """cMessage 28 47 51/W/R 80
aOptions 28 65
cColorNorm 28 53/R/R 54/W 57/W/R 59 60/R/R 61 80
cColorHigh 30 55/W 58/W 80
aOptionsOK 31 64/W 67 72 73/W 80
cOption 32 65/A 66/R/R 67
nPos 33 59/W 60/R/R
xMessage 85 110 112 115 116 117/R/R 118 120 123
aOptions 85 119/R/R 120/W 138
cColorNorm 85 126/R/R 127/W 130/W/R 132 133/R/R 134 153
nDelay 85 153
cMessage 87 111/W 113/RW 116/W 118/W 123/W 153
cColorHigh 88 128/W 131/W 153
aOptionsOK 89 137/W 140 145 146/W 153
cString 90 112/A 113/A/R 138/A 139/R/R 140
nPos 91 132/W 133/R/R""".splitlines():
            name,n,spec=row.split(' ',2)
            yield item(name,int(n),spec)

audit={(a['profile'],tuple(a['at'])):a for a in map(json.loads,(H/'audit.jsonl').read_text().splitlines())}
for s,src in json.loads((H/'after.json').read_text()).items():
    unit='src/rtl/'+s+'.prg'
    b=Path(unit).read_bytes()
    assert sha(b)==src['sha256']
    records=list(oracle(s,b))
    assert len(records)==len(src['rows'])
    for v in sys.argv[1:]:
        cmd=[D/('i'+v)/'bin/hbci','--project',Path.cwd(),'--state-dir',D/('hist'+v),'--profile',s]
        def run(*args):
            r=sp.run(cmd+list(args),capture_output=True)
            assert r.returncode in (0,3),r.stderr
            return json.loads(r.stdout)
        run('init','--file',unit,'-I',str(Path.cwd()/'include'),'--mode','0','--replace')
        assert run('index')['summary']['accepted']==1
        for edits,row in zip(records,src['rows']):
            l,c,start,end,name,kind,to=row['site']
            old=audit[s,(l,c)]
            assert edits==old['edits'],(s,name,edits,old['edits'])
            assert edits[0]==[start,end,kind]
            w=b
            for i,j,_ in reversed(edits):w=w[:i]+to.encode()+w[j:]
            assert sha(w)==old['input']
            t=time.monotonic()
            a=run('rename-preview','--at',unit,str(l),str(c),'--to',to)
            ms=round(1000*(time.monotonic()-t),2)
            print(v,s,l,c,ms,a['decision'],len(a.get('changes',[])),a.get('reason',''),flush=True)
            if a['decision']!='preview': continue
            assert sha(a['diff'].encode())==old['diff'] and a['runs'][2]['input']==sha(w)
            facts={tuple(x['interval']):x['fact'] for x in a['evidence']}
            assert [[x['start'],x['end']] for x in a['changes']]==[e[:2] for e in edits]
            decl=facts[start,end]
            assert decl[0]=='declaration' and decl[2]==kind
            for i,j,r in edits[1:]:
                assert facts[i,j][:4]==['reference',decl[1],[start,end],r]
            with tempfile.TemporaryDirectory(dir=D) as td:
                f=Path(td)/unit
                f.parent.mkdir(parents=True)
                f.write_bytes(b)
                sp.run(['git','apply','-'],cwd=td,input=a['diff'].encode(),check=True)
                assert f.read_bytes()==w
                if v in ('b7776511','c8f9aa4d'):
                    cmd[2]=Path(td)
                    run('init','--file',unit,'-I',str(Path.cwd()/'include'),'--mode','0','--replace')
                    assert run('index')['summary']['accepted']==1
                    found=run('references','--at',unit,str(l),str(c))
                    delta=len(to.encode())-(end-start)
                    expect=[[i+n*delta,j+(n+1)*delta,r] for n,(i,j,r) in enumerate(edits[1:],1)]
                    got=[[*x['site'][3:],x['access']] for x in found['rows']]
                    assert sorted(got)==expect,(s,name,got,expect)
                    cmd[2]=Path.cwd()
        assert Path(unit).read_bytes()==b
