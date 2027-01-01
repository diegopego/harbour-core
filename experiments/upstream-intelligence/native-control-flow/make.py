"""Invoke the official target in a private cwd with the installed capture shim."""
from pathlib import Path
import json
import sys
import tempfile
d=Path(sys.argv[1])
pkg=d/'p/lib/hbci/current'
sys.path.insert(0,str(pkg))
import capture
root=Path.cwd()
module='src/rtl'
capture.make_identity(root,[module])
run=capture.run
for debug in (False,True):
    def configure(argv,*args,**kwargs):
        if debug and argv[0]=='make':
            argv.insert(1,'HB_BUILD_DEBUG=yes')
        return run(argv,*args,**kwargs)
    capture.run=configure
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        r=capture.capture(Path(tmp)/'make',root,module,['browse.c'],pkg/'build/reference/harbour')
        assert r['status']==0 and 'browse.c' in r['products']
        invocation,=r['invocations']
        assert invocation['status']==0 and not invocation['response_files']
        print(json.dumps(dict(debug=debug,args=[arg.replace(str(root),'$ROOT') for arg in invocation['argv'][1:]],
                              product=r['products']['browse.c'])))
from types import SimpleNamespace
import flow
with tempfile.TemporaryDirectory(dir=d) as tmp:
    cfg=SimpleNamespace(unit=Path('src/rtl/browse.prg'),include=Path('include'),hbp=None,profile='default')
    flow.collect(cfg,Path(tmp))
    assert capture.fingerprint(Path(tmp)/'3/out/browse.c')==r['products']['browse.c']
