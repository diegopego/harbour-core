"""Exercise the actual external gate against fresh installed audits."""
from pathlib import Path
import sys, json, subprocess
from hashlib import sha256

d, cli = map(Path, sys.argv[1:])
project = d/'waivers'
project.mkdir()
state = d/'gate-state'
policy = Path(__file__).resolve().parent.parent/'76-80-diagnostics/policy.py'
src = project/'a.prg'
header = project/'nested.ch'
header.write_text('#define V 1\n')
(project/'via.ch').write_text('#include "nested.ch"\n')
prefix = '#include "via.ch"\nSTATIC FUNCTION Mint()\n'
direct = prefix+'   RETURN Etch( V )\n'
block = '{|| Etch( V )}'
single = prefix+'   RETURN '+block+'\n'
(project/'b.prg').write_text(direct)

def ask(*args, profile='one'):
    return json.loads(subprocess.check_output([cli,'--project',project,'--profile',profile,'--state-dir',state,*args]))

def prepare(body):
    src.write_text(body)
    assert ask('update')['summary']['accepted']==2
    return ask('audit','--unit','a.prg','--name','Etch')

def check(tag, base, status, profile='one', unit='a.prg', obsolete=False):
    digest=sha256(json.dumps(base,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    item=dict(occurrence='legacy' if obsolete else base['rows'][0]['occurrence'],
              origin='s1',reason='fixture',until='2099-01-01',baseline=digest)
    cfg=dict(project=str(project),profile=profile,level='block',existing='check',name='Etch',
             unit=unit,baseline=dict(audit=base,digest=digest),exceptions=[item])
    (d/'settings').write_text(json.dumps([cfg]))
    p=subprocess.run([sys.executable,policy,d/'settings',project,profile,state,'--cli',cli],capture_output=True)
    result=json.loads(p.stdout)
    delta=result['migration']
    print(tag,p.returncode,[x['status'] for x in delta['changes']],delta['invalid'],delta['exceptions'][0]['decision'])
    assert delta['changes'] and all(x['status']==status and x['reason'] for x in delta['changes'])
    assert (delta['exceptions'][0]['decision']=='applied')==(status=='excepted')==(p.returncode==0)
    assert result['certification']=='unavailable'

src.write_text(direct)
for profile in ('one','two'):
    ask('init','--file','a.prg','--file','b.prg',profile=profile)
    ask('index',profile=profile)
base=prepare(direct)
check('stable',base,'excepted')
check('unit',base,'review',unit='b.prg')
ask('update',profile='two')
check('profile',base,'review',profile='two')
check('legacy-baseline',dict(base,identity_version=1),'review')
check('legacy-waiver',base,'existing',obsolete=True)
prepare('\n\n'+direct)
check('shift',base,'excepted')
prepare(direct.replace('Etch( V )','Etch( V ) + Etch( V )'))
check('duplicate',base,'review')
b=prepare(single)
check('block',b,'excepted')
prepare(single.replace('Mint','Lime'))
check('move',b,'new')
prepare(prefix+'   RETURN { '+block+', '+block+' }\n')
check('siblings',b,'review')
nested=prefix+'   RETURN {|| '+block+' }\n'
n=prepare(nested)
check('nested',n,'excepted')
prepare(nested.replace('Mint','Lime'))
check('nested-move',n,'new')
header.write_text('#define V 2\n')
prepare(direct)
check('transitive',base,'review')
