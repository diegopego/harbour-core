"""Physical oracle for the five deltas. Compile the same inputs with and without probes."""
import sys
import tempfile
import uuid
from pathlib import Path

d = Path(sys.argv[1])
current = d/'current/lib/hbci/current'
sys.path.insert(0, str(current))
from live import recipe, invoke
from transport import decode

expect = {'dirscan': [(57,13,'AFILE',53,10),(91,16,'AFILE',83,10),(121,16,'AFILE',115,23)],
          'menuto': [(305,13,'AMENUITEM',303,10),(310,17,'AMENUITEM',303,10)]}
unit = d/'i18n.prg'
unit.write_text('''FUNCTION Voices( tone )
   LOCAL r := Chime( hb_i18n_gettext_noop( "alto" ) )
   RETURN Chime( tone ) + Chime( r )
STATIC FUNCTION Chime( note )
   RETURN note
''')
area = Path(tempfile.mkdtemp(dir=d))
for name in (*expect, 'i18n'):
    source = unit if name == 'i18n' else Path.cwd()/'src/rtl'/(name+'.prg')
    cfg = recipe(d,source,[Path.cwd()/'include'],[],0,installation=current,cwd=d)
    run = uuid.uuid4().hex
    for label in ('current','trace'):
        file = d/(label+'-'+name+'.tsv')
        proc,products,_,ms = invoke(cfg,d/label/'lib/hbci/current/build/observed/harbour',
                                    area/(label+'-'+name),run,file)
        assert proc.returncode == 0, proc.stderr
        pair = file.read_bytes(),products
        if label == 'current':
            reference = pair
        else:
            assert pair == reference
    result = decode(pair[0],run,cfg,0)
    evidence = result['evidence']
    nodes = evidence['expression_origins']
    if name == 'i18n':
        assert proc.stderr.splitlines().count(b"I18N-COPY") == 1
        graph = evidence["relations"]
        def at(line,col):
            key, = [k for k,n in nodes.items() if n["site"] and (n["site"]["line"],n["site"]["column"]) == (line,col)]
            return key
        transformed = at(2,22)
        assert transformed not in {str(k) for k in graph["dispatch"]}
        assert nodes[transformed]["decision"] == "reduced"
        for line,parent,child in ((2,15,22),(3,11,18),(3,27,34)):
            edges = [e for e in graph["edges"] if e["parent"] == at(line,parent)]
            assert [(e["role"],e["position"],e["child"]) for e in edges] == [(r,1,at(line,child)) for r in ("argument","push")]
        print("i18n memcpy 1, no dispatch for reduced node, 3/3 children, identical products and streams")
        continue
    marks = [int(line.split()[1]) for line in proc.stderr.splitlines()
             if line.startswith(b'MARK ') and line.endswith(b' 1')]
    for line,col,word,decl,dc in expect[name]:
        (key,node), = [(k,n) for k,n in nodes.items() if n["site"] and
                       (n["site"]["line"],n["site"]["column"])==(line,col)]
        origin = evidence['origin_graph'][node['origin']]
        binding, = node['bindings']
        target = result['declarations'][binding['target']]
        projected, = [v for v in result['references'] if (v['line'],v['column']) == (line,col)]
        def verify_site():
            assert marks.count(int(key)) == 1
            assert binding['target'] == projected['identity'] == target['identity']
            assert node['owner_id'] == binding['owner'] == target['owner_id']
            assert [s['phase'] for s in node['steps']] == (['create','check-method'] if line == 310 else ['create'])
            observed = (target['name'],target['line'],target['column'],binding['role'],binding['emitted'],
                        projected['access'],origin['kind'],origin['file'],origin['line'],origin['column'])
            expected = (word,decl,dc,'A','A','A','physical',str(source),line,col)
            assert observed == expected

        verify_site()
        for obj,field,wrong in [(binding,'target',0),(binding,'role','U'),(origin,'line',0),
                                (projected,'access','U'),(node,'owner_id',0)]:
            original = obj[field]
            obj[field] = wrong
            try:
                verify_site()
            except AssertionError:
                pass
            else:
                raise AssertionError((name,line,field))
            finally:
                obj[field] = original
        verify_site()
        print(name,line,col,word,'VARREF A',target['owner'],decl,dc,'physical',origin['interval'])
