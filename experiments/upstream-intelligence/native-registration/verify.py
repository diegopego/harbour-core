"""Query independent pre-count producer cuts from their own installed CLIs."""
from pathlib import Path
import subprocess as sp
import json
import sys

d, lab = map(Path,sys.argv[1:])
unit = lab/'control.prg'
for name in ('member','send','match','literal','receiver','child','provider','selection'):
    area = d/('cut-'+name)
    def q(*args):
        cmd = [area/'p/bin/hbci','--project',Path.cwd(),'--profile',name,'--state-dir',area/'state',*args]
        return json.loads(sp.check_output(cmd))
    q('init','--file',unit,'-I',Path.cwd()/'include','--warnings','3','--replace')
    result=q('index')
    assert result['summary']['accepted']==1,(name,result)
    page=q('registration','--at',unit,'16','4')
    assert page['counts']==dict(send=int(name!='send'),declaration=int(name!='member')), (name,page['counts'])
    if name=='send':
        print(name,'declaration preserved')
        continue
    row,=[r for r in page['rows'] if r['kind']=='send']
    lit,ref,_=row['arguments']
    assert row['owner']['name']=='PEBBLE' and row['selector']=='ADDMETHOD'
    assert (row['receiver'] is None)==(name=='receiver')
    assert lit['literal']==(None if name=='literal' else 'Mark')
    assert (ref['expression'] is None)==(name=='child')
    assert (ref['selection'] is None)==(name in ('child','selection'))
    assert (ref['provider'] is None)==(name in ('child','selection','provider'))
    if ref['provider']:
        assert ref['provider']['name']=='OCHRE'
    at_label=q('registration','--at',unit,'16','12')
    assert at_label['counts']['send']==int(name!='match'),(name,at_label['counts'])
    print(name,ref['first_missing'],at_label['counts'])
