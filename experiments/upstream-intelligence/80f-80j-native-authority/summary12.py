"""Check original denominators, preserve per-profile failures and cost samples."""
import json
from pathlib import Path
import sys

lab = Path(__file__).resolve().parent
sys.path.insert(0,str(lab.parent/'76-80-diagnostics'))
from summarize import records, summary

area = Path(sys.argv[1])
old = lab.parent/'80a-80e-authority/results'


def read(path):
    return json.loads(path.read_text())


def current(path):
    j = read(path)
    recipes = j['r18']['recipes']
    expected = read(old/'recipes.json')
    assert len(recipes) == len(expected) == 18
    for name, data in expected.items():
        for field in ('mode','status','lexical'):
            assert recipes[name][field] == data[field]
    assert j['core']['summary'] == read(old/'core.json')['summary']
    assert j['rtl-index']['summary']['accepted'] == j['rtl-update']['summary']['reused'] == 74
    assert j['pair']['after'] == read(old/'pair.json')['after']
    assert j['distribution']['repeatable_manifest']
    adoption = j['adopt']
    assert adoption['query_count'] == 12
    assert adoption['mismatches'] == ['Onde o método GetReadVar é registrado?']
    missing = json.loads(adoption['questions'][1]['reply'])
    assert missing['first_missing'] == 'authority.class_registration' and not missing['rows']
    migration = j['migrate']
    levels = j['levels']
    codes = {k:v['code'] for k,v in levels.items() if 'code' in v}
    assert codes == read(old/'differential.json')['final']['codes']
    return dict(recipes={k:v['status'] for k,v in recipes.items()},core=j['core'],
                rtl=[j['rtl-'+k] for k in ('index','update')],pair=j['pair']['after'],
                calls=j['calls']['evidence']['client_matches'],distribution=True,
                cost=migration['cost'],rss=migration['child_kib'],disk=migration['disk_bytes'],
                failure=migration['failure'],header=migration['migration']['header']['invalid'],
                codes=codes,control=levels['control'],origin=j['origin'],audit=j['cost'],
                adoption=[[q['profile'],q['question'],q['result']] for q in adoption['questions']],
                missing=missing)


result = dict(current=current(area/'current'))
if (area/'current2').is_file():
    result['repeat'] = current(area/'current2')
if (area/'historical').is_file():
    hist = summary(read(area/'all'),list(records(area/'historical')))
    baseline = read(old/'historical.json')
    for field in ('recipes','contrib','descriptors','suites','link','adoption','rollback','distribution'):
        assert hist[field] == baseline[field], field
    for key, data in baseline["scale"].items():
        for field,value in data.items():
            if field != "update_ms":
                assert hist["scale"][key][field] == value, (key,field)
    result['historical'] = hist
print(json.dumps(result,ensure_ascii=False))
