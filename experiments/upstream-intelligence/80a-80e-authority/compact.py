"""Retain comparable samples and denominators, omit temporary trees."""
import json
from pathlib import Path
import sys

area, out = map(Path,sys.argv[1:])
out.mkdir(exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'76-80-diagnostics'))
from summarize import summary, records


def read(name):
    return json.loads((area/name).read_text())


def save(name, value):
    (out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


old = read('recheck')
historical = summary(old,list(records(area/'hist')))
save('historical.json', historical)
final = {k:read('run/'+k+'.json') for k in ('levels','migrate')}
recipes = read('r18.json')['recipes']
assert {k:r['status'] for k,r in recipes.items()} == historical['recipes']
save('recipes.json', {k:{a:r[a] for a in ('mode','status','lexical','historical_ms','current_ms')}
                      for k,r in recipes.items()})
save('pair.json',read('pair.json'))
core = read('run/core.json')
assert core['summary']==historical['core_calls']['summary']
save('core.json',core)
assert read('run/rtl-index.json')['summary']['accepted']==74
assert read('run/rtl-update.json')['summary']['reused']==74
for key in ('stdout','stderr','product'):
    assert old['levels']['control'][key] == final['levels']['control'][key]
results = {}
for label, report in [('base',old),('final',final)]:
    levels, migration = report['levels'], report['migrate']
    codes = {k:r['code'] for k,r in levels.items() if 'code' in r}
    page = levels['intl']['audit']
    assert [r['line'] for r in page['rows']] == [78,102,125,255,271]
    delta = migration['migration']['replacement']
    results[label]=dict(control=levels['control'],codes=codes,levels={k:levels[k]['ms'] for k in
                        ('off','audit','warn','block')},intl_gaps=page['gaps'],cost=migration['cost'],
                        rss=migration['child_kib'],disk=migration['disk_bytes'],
                        header=migration['migration']['header']['invalid'],
                        removed=len(delta['removed']),unconfirmed=len(delta['unconfirmed']))
assert results['base']['codes']==results['final']['codes']
adopt=read('run/adopt.json')
assert adopt['mismatches']==['Onde o método GetReadVar é registrado?']
results.update(rtl=[read('run/rtl-'+op+'.json')['summary'] for op in ('index','update')],
               adoption=adopt['mismatches'],queries=adopt['query_count'],
               distribution=read('run/distribution.json')['repeatable_manifest'],
               calls=read('run/calls.json')['evidence']['client_matches'])
save('differential.json',results)
