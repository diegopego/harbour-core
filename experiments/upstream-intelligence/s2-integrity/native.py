"""Add stderr-only witnesses to a disposable copy of the private S1 stress build."""
from pathlib import Path
import sys

d = Path(sys.argv[1])
lab = Path('experiments/upstream-intelligence').resolve()
s1 = lab/'s1-integrity'
product = sys.argv[2]


def instrument(pkg):
    p = pkg/'hbci_runtime/build.py'
    source = p.read_text()
    anchor = '    flags = [*FLAGS'
    assert source.count(anchor) == 1
    p.write_text(source.replace(anchor, '''    body = overlay/'include/hbexprb.c'
    anchor = 'memcpy( pSelf, pArg, sizeof( HB_EXPR ) );'
    assert body.read_text().count(anchor) == 1
    body.write_text(body.read_text().replace(anchor, anchor + r' fprintf( stderr, "I18N-COPY\\n" );'))
    ''' + anchor.lstrip()))
    p = pkg/'hbci_runtime/observer.c'
    source = p.read_text()
    anchor = "      occurrence->role = role;"
    assert source.count(anchor) == 1
    p.write_text(source.replace(anchor, anchor + '''
   if( occurrence && role == 'A' )
      fprintf( stderr, "MARK %lu %d\\n", occurrence->id, expr->ExprType == HB_ET_VARREF );'''))


code = (s1/'lifetime.py').read_text().replace("(s/'PRODUCT').read_text().strip()", 'product')
code = code.replace('observer.write_text(src)', 'observer.write_text(src)\ninstrument(pkg)')
exec(compile(code, str(s1/'lifetime.py'), 'exec'), dict(__file__=str(s1/'lifetime.py'),
                                                      instrument=instrument, product=product))
