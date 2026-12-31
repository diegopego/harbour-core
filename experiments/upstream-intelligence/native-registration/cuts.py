"""Only mutate temporary Git exports of the frozen package, before collection."""
from pathlib import Path
import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor

d, product = Path(sys.argv[1]), sys.argv[2]
lab = Path('experiments/upstream-intelligence/hbci')
cuts = {
    'member': [('&& token && HB_COMP_PARAM->pLastMethod )','&& token && HB_FALSE )')],
    'match': [('token = first; token && token != end','token = first; HB_FALSE && token != end')],
    'send': [('if( parent && list && list->ExprType','if( HB_FALSE && parent && list && list->ExprType')],
    'child': [('child && child->role != \'B\' && child->parent == parent->parent ?', 'HB_FALSE ?')],
    'selection': [("if( ! expr || ! up17_enabled() || ( occurrence = find( expressions, expr ) ) == NULL ||", "if( ! expr || expr->ExprType == HB_ET_FUNREF || ! up17_enabled() || ( occurrence = find( expressions, expr ) ) == NULL ||")],
    'provider': [("if( routine && routine->role == 'F' )","if( HB_FALSE )"),
                 ("owner && owner->role == 'F' && ( symbol->cScope & HB_FS_LOCAL ) ? owner->id : 0","0UL")],
    'literal': [('if( arg->ExprType == HB_ET_STRING && arg->nLength <= 256 )','if( HB_FALSE )')],
    'receiver': [("receiver && receiver->role != 'B' && receiver->parent == parent->parent ?", "HB_FALSE ?")],
}
def build(name):
    area = d/('cut-'+name)
    area.mkdir()
    archive = sp.check_output(['git','archive',product,lab/'install.py',lab/'hbci_runtime'])
    sp.run(['tar','-xC',area],input=archive,check=True)
    observer = area/lab/'hbci_runtime/observer.c'
    text = observer.read_text()
    for old,new in cuts[name]:
        assert text.count(old)==1,(old,name)
        text = text.replace(old,new)
    observer.write_text(text)
    sp.run([sys.executable,area/lab/'install.py','install','--compiler-source','.',
            '--prefix',area/'p'],check=True)
with ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(build,cuts))
