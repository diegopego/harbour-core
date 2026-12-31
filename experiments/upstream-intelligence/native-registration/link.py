"""Lab cross-check of bridge evidence. Neither link nor relocation runs the product."""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess as sp
import sys

state, prefix = map(Path,sys.argv[1:])
cmd = [prefix/'bin/hbci','--project',Path.cwd(),'--state-dir',state,'--profile','w3']
unit = 'src/rtl/tgetlist.prg'
result = json.loads(sp.check_output([*cmd,'observe-link','--unit',unit,'--lib-dir',Path.cwd()/'lib/linux/gcc']))
assert result['link_status']==0
dbfile, = state.rglob('index.sqlite')
with sqlite3.connect(dbfile.as_uri()+'?mode=ro',uri=True) as db:
    payload, = db.execute('SELECT payload FROM build_evidence WHERE id=? AND snapshot=?',
                          (result['build'],result['snapshot'])).fetchone()
data = json.loads(payload)
obj, = [o for o in data['objects'] if o.get('language')=='C_gerado_Harbour']
folder = Path(obj['cwd'])
binary = folder/'linked'
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(binary)==data['link']['binary']['sha256'] and sha(folder/obj['object'])==obj['fingerprint']['sha256']
print('build',result['build'],'selected',result['selected'],'ELF',sha(binary))
print('caller.o',sha(folder/obj['object']))
nm = sp.check_output(['nm',binary],text=True).splitlines()
for line in ('82','83','89'):
    page=json.loads(sp.check_output([*cmd,'registration','--at',unit,line,'11']))
    row, = [r for r in page['rows'] if r['kind']=='send']
    assert row['generation']==obj['generation'] and page['snapshot']==result['snapshot']
    assert row['products']['tgetlist.c']['sha256']==obj['c_product']['sha256']==sha(obj['source'])
    ref, = [a for a in row['arguments'] if a['role']=='function_ref']
    slot = obj['selected_slots'][str(ref['selection']['symbol'])]
    assert slot['slot']==ref['symbol']['slot'] and slot['name']==ref['symbol']['name']
    elf,rel = slot['elf_symbol'],slot['relocation']
    assert elf['bind']=='LOCAL' and elf['kind']=='FUNC' and rel['symbol']==elf['section']
    assert rel['addend']==elf['value'] and rel['kind']=='R_X86_64_64'
    symbol, = [s for s in nm if s.endswith(' t '+elf['name'])]
    print(line,'slot',slot['slot'],'C',slot['line'],'reloc',rel['offset'],'addend',rel['addend'],symbol)
