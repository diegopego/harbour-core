"""Apply P1 and one token-to-expression observation to an isolated compiler tree."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def substitute(root, filename, needle, text):
    path = root / filename
    original = path.read_text()
    if original.count(needle) != 1:
        raise ValueError(f"{filename}: expected one observation point")
    path.write_text(original.replace(needle, text))


def apply(root, p1_only=False):
    needle = '      HB_TRACE( HB_TR_DEBUG, ( "hb_compExprNewFunCall(%s)", pName->value.asSymbol.name ) );'
    p1 = (HERE.parent / "spike-02/precall.inc").read_text()
    substitute(root, "include/hbexpra.c", needle, p1 + needle)
    if p1_only:
        return
    declaration = "extern void hb_compAstRoutines( HB_COMP_DECL );"
    substitute(root, "include/hbcomp.h", declaration, declaration + """
extern PHB_EXPR hb_compAstCallToken( PHB_EXPR, HB_SIZE, HB_SIZE );""")
    implementation = "/* Use the same zero-based slot as the generated pcode."
    substitute(root, "src/compiler/asthook.c", implementation, r'''PHB_EXPR hb_compAstCallToken( PHB_EXPR expr, HB_SIZE join, HB_SIZE expansion )
{
   fprintf( hb_compAstStream, "{\"event\":\"callToken\",\"origin\":%lu,"
            "\"node\":%lu,\"join\":%lu,\"expansion\":%lu,\"name\":",
            ( unsigned long ) expr->origin, ( unsigned long ) expr->astNode,
            ( unsigned long ) join, ( unsigned long ) expansion );
   hb_astString( expr->value.asSymbol.name );
   fputs( "}\n", hb_compAstStream );
   return expr;
}

''' + implementation)
    rule = "FunIdentCall: IdentName '(' ArgList ')'   { $$ = hb_compExprNewFunCall( HB_COMP_LOCATE( hb_compExprNewFunName( $1, HB_COMP_PARAM ), $<origin>1 ), $3, HB_COMP_PARAM ); }"
    substitute(root, "src/compiler/harbour.y", rule, """FunIdentCall: IdentName '(' ArgList ')'
              {
                 PHB_EXPR name = HB_COMP_LOCATE( hb_compExprNewFunName( $1, HB_COMP_PARAM ), $<origin>1 );
#ifdef HB_AST_HOOK_TEST
                 name = hb_compAstCallToken( name, $<joinId>1, $<expansion>1 );
#endif
                 $$ = hb_compExprNewFunCall( name, $3, HB_COMP_PARAM );
              }""")


if __name__ == "__main__":
    apply(Path(sys.argv[1]), "--p1-only" in sys.argv[2:])
