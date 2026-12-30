"""Separate differential after the original strict assertion, same 18 recipes."""
import json, sys, subprocess
from pathlib import Path

root=Path(__file__).resolve().parent.parent
source=root/'hbci/tests/cumulative.py'
code=source.read_text()
projection=code[code.index('def lexical_projection'):code.index('def replay(')]
if len(sys.argv)==4:
    sys.path.insert(0,sys.argv[1])
    from transport import decode
    exec(projection)
    print(json.dumps(lexical_projection(decode,Path(sys.argv[2]),json.load(sys.stdin))))
    sys.exit()

directory=Path(sys.argv[1])
versions=['abi9','prior','abi11','legacy-base','abi13','base','abi15','current']
diffs={v:{} for v in versions}
def compare(area,recipe,name,status,baseline,original,first=None):
    for v in versions:
        package=directory/v/'lib/hbci/current'
        build=json.loads((package/'build/build.json').read_text())
        tested=original(area,build,recipe,name,status,area/v)
        for k in ('status','stdout','stderr','products'):
            assert tested[k]==baseline[k],(v,name,k)
        if status:
            diffs[v][name]='invalid'
            continue
        result=json.loads(subprocess.check_output([sys.executable,'-B',__file__,package,area/v/(name+'.tsv'),'decode'],
                                                  input=json.dumps(recipe).encode()))
        base=json.loads(json.dumps(first))
        delta={}
        for category in base:
            a,b=base[category],result[category]
            added=[x for x in b if x not in a]
            removed=[x for x in a if x not in b]
            assert sorted([x for x in b if x not in added]+removed)==a
            if added or removed:
                delta[category]=[added,removed]
        diffs[v][name]=delta
        if v=='current': assert delta==diffs['abi15'][name]

sys.path.insert(0,str(directory/'current/lib/hbci/current'))
import authority
assert authority.load()[1]
sys.path.pop(0)
del sys.modules['build']
sys.argv=['cumulative.py',subprocess.check_output(['mktemp','-d','/tmp/hb-up19.XXXXXXXX'],text=True).strip()]
anchor='        assert first == second, (name, first, second)'
assert code.count(anchor)==1
code=code.replace(anchor,'        compare(area,recipe,name,status,baseline,original,first)').replace(
    '    lexical = None','    if status: compare(area,recipe,name,status,baseline,original)\n    lexical = None')
exec(compile(code,str(source),'exec'),dict(__file__=str(source),compare=compare))
assert all(len(v)==18 for v in diffs.values())
(directory/'abis.json').write_text(json.dumps(diffs,indent=2).replace(str(root.parents[1]),'$CORE'))
