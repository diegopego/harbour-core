import csv, json, subprocess, re
from pathlib import Path as P
rev='4b1fbdf964b8520ccd3a03d710512e50df682f53'
url='https://github.com/harbour/core/blob/'+rev+'/'
rows=list(csv.DictReader(open('../inventario.tsv'),delimiter='\t'))
sha={r['caminho']:r['git_blob'] for r in rows}
paths=['']+list(sha)
def source(p):
    return subprocess.check_output(['git','-C','../..','show',rev+':'+p]).decode('utf8')
def doc(d):
    return d/('INDEX.md' if d==P('.') else 'README.md')
def save(records):
    P('manifest.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
