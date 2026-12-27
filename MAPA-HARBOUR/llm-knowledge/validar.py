"""Execute em llm-knowledge com python3 -B validar.py."""
import sys, copy
sys.path.insert(0,'_audit')
from base import *
subprocess.run(['python3','../verificar.py','../..'],check=True)
def check(ok,reason):
    if not ok:
        raise ValueError(reason)
assigned={r['caminho'] for r in rows if r['bloco']<='B005'}
check(len(assigned)==66,'escopo')
dirs={d for p in assigned for d in P(p).parents}
all_dirs={d for p in sha for d in P(p).parents}
sizes={p:len(source(p).splitlines()) for p in assigned}
with open('_audit/cobertura.tsv','w') as out:
    print('pasta\tdiretos\tdescritos\tpendentes',file=out)
    for d in sorted(all_dirs):
        files={p for p in sha if P(p).parent==d}
        print(d,len(files),len(files&assigned),len(files-assigned),sep='\t',file=out)
docs={p:p.read_text() for p in P('.').rglob('*.md')}
links=r'\[[^\]]+\]\(([^)]+)\)'
for p,s in docs.items():
    for x in re.findall(links,s):
        if x.startswith(url):
            name=x[len(url):].split('#')[0]
            check(name in sha,x)
        else:
            check((p.parent/x).is_file(),x)
for d in dirs:
    body=docs[doc(d)]
    for child in dirs-{P('.')}:
        if child.parent==d:
            check('('+child.name+'/README.md)' in body,str(child))
    headers=re.findall('^### (.+)$',body,re.M)
    check(sorted(headers)==sorted(P(p).name for p in assigned if P(p).parent==d),str(d))
check({p for p in docs if p.name=='README.md'}=={d/'README.md' for d in dirs},'órfãos')
def validate(data):
    check(len(data)==len(rows),'quantidade')
    for r,m in zip(rows,data):
        p=r['caminho']
        check((m['path'],m['block'],m['blob'])==(p,r['bloco'],sha[p]),'identidade')
        if p not in assigned:
            check((m['status'],m['document'],m['review'],m['dependencies'],m['evidence'])==('pendente',None,None,{},[]),'escopo')
            continue
        dest=doc(P(p).parent)
        check(m['document']==str(dest) and m['status']=='descrito' and m['review']=='autorrevisado','estado')
        entry=docs[dest].split('### '+P(p).name+'\n')[1].split('\n### ')[0]
        refs=re.findall(links,entry)
        primary=url+p+'#L1-L'+str(sizes[p])
        check(m['evidence']==[primary] and primary in refs,'evidência')
        deps={x[len(url):]:sha[x[len(url):]] for x in refs if x.startswith(url) and x!=primary}
        check(deps and m['dependencies']==deps,'dependências')
data=list(map(json.loads,open('manifest.jsonl')))
validate(data)
for label,change in [('remoção',lambda a:a.pop()),('duplicação',lambda a:a.__setitem__(1,a[0])),('blob',lambda a:a[0].update(blob='0'*40)),('evidência',lambda a:a[0].update(evidence=[])),('dependências',lambda a:a[0].update(dependencies={}))]:
    altered=copy.deepcopy(data)
    change(altered)
    try:
        validate(altered)
    except ValueError as e:
        print(label,'rejeitada por',e)
    else:
        raise ValueError(label)
print('OK',len(assigned),'entradas',len(dirs),'índices de',len(all_dirs),'pastas')
