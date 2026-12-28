"""Same direct inputs and one synthetic execution, separate indexes."""
from pathlib import Path
import json
import sys
import subprocess

area, before, after, client = map(lambda p: Path(p).resolve(), sys.argv[1:])
lab = Path(__file__).resolve().parent.parent
root = lab.parents[1]
sys.path.insert(0, str(after/'lib/hbci/current'))
import dispatch
import authority
sys.path.insert(0, str(lab/'66-70-dispatch'))
from public import Project, overlay, build, run, digest, check

area.mkdir()
source = lab/'66-70-dispatch/fixtures'
overlay(area)
trace = run(build(area, source))
trace['inputs'] = {f.name:digest(f) for f in source.iterdir() if f.suffix in ('.prg','.ch')}
check(trace)
result = {}
for label, prefix in [('before',before), ('after',after)]:
    cli = prefix/'bin/hbci'
    version = json.loads(subprocess.check_output([cli,'version']))
    report = result[label] = dict(release=version['release'], abi=version['observer_abi'])
    state = area/label
    state.mkdir()

    def profile(folder, key, *units):
        p = Project(state, folder, key, cli, client, units)
        cold = p.ask('index')
        assert cold['summary']['accepted'] == len(units), cold
        assert p.ask('update')['summary']['reused'] == len(units)
        return p

    rtl = ['src/rtl/'+name+'.prg' for name in ('alert','adir','achoice')]
    p = profile(root, 'rtl11', *rtl)
    for unit,line,col,to,n in [(rtl[0],'28','37','cNormal',11),(rtl[1],'52','10','nEntries',4)]:
        page = p.ask('rename','--at',unit,line,col,'--to',to)
        via = json.loads(subprocess.check_output([client,cli,root,p.state,p.profile,'rename',unit,line,col,to]))
        assert via['decision'] == page['decision']
        assert len(page['rows']) == (n if label == 'before' else 0)
        refs = p.ask('references','--at',unit,line,col)
        report[to] = dict(decision=page['decision'], count=len(page['rows']), refs=refs['observed'])
        assert refs['observed'] > 0
        if label == 'after':
            assert page['rule'] == 'authority.rebinding'
    if label == 'after':
        for cmd in ('value-flow','effects','fields','classes'):
            page = p.ask(cmd,'--name','Alert')
            assert page['truncated'] and not page['rows'] and page['first_missing'].startswith('authority.')
            report[cmd] = page['first_missing']
    p = profile(lab/'71-75-refactor/fixtures','capture','capture.prg','dynamic.prg')
    report['captures'] = p.ask('captures')['observed']
    macro = p.ask('audit','--unit','dynamic.prg','--name','Str')
    report['macro'] = next(records for key,_,records in macro['boundaries'] if key == 'dynamic.macro')
    assert report['captures'] and report['macro']
    p = profile(lab/'51-55-calls/fixtures','callback','callback.prg')
    edges = p.ask('call-graph','--name','NeverCalled','--direction','callers')['rows']
    assert [e['state'] for e in edges] == ['reference_only']
    report['never'] = edges[0]['state']
    p = profile(source,'trace','dispatch.prg','provider.prg')
    pin = p.attach(state/'session.json','Result',trace,'vm')
    page = p.compare('Result',pin)
    observed = [r for r in page['rows'] if r['kind']=='observed']
    report['selection'] = [[r['evidence'][k] for k in ('sequence','parent','receiver_class','provider','body','frame')]
                           for r in observed]
    assert len(observed) == 14
    report['candidates'] = sum(r['kind']=='candidate' for r in page['rows'])
    assert bool(report['candidates']) == (label == 'before')
    same = [r['occurrence_candidates'] for r in observed if r['evidence']['line']==13]
    assert len(same)==2 and same[0]==same[1] and len(same[0])==2
    p = profile(lab/'76-80-diagnostics/fixtures','mixed','module.prg')
    report['spelling'] = {}
    for name in ('Str','STR','sTr','_','é','a-b','a'*64):
        args = ['audit','--unit','module.prg','--name',name]
        if (label == 'before' and name in ('é','a-b')) or (label=='after' and len(name)==64):
            report['spelling'][name] = json.loads(p.ask(*args,fail=True))['error']
        else:
            page = p.ask(*args)
            report['spelling'][name] = [page['rule'], page['observed']]
            if name in ('Str','STR','sTr'):
                assert page['observed'] == 1
            elif label=='after':
                assert 'selector.unobserved' in page['gaps']
for key in ('captures','selection','never'):
    assert result['before'][key] == result['after'][key]
for key in ('cNormal','nEntries'):
    assert result['before'][key]['refs'] == result['after'][key]['refs']
result.update(session=trace['session'],artifact=trace['artifact'])
print(json.dumps(result,ensure_ascii=False,indent=2))
