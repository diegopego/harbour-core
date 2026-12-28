#include "boundary.ch"

PROCEDURE Main()
   LOCAL c := BoundaryValue()
   LOCAL n := NIL

   ? "conversion", Checked( c, @n ), n
   ? "conversion-failure", Checked( "abc", @n ), n
   ? "assertion-observed-value", ValType( c ), c
   ? "header-origin", BOUNDARY_CALL()
   RETURN

STATIC FUNCTION Checked( c, n )
   LOCAL nParsed
   n := NIL
   IF ! HB_ISSTRING( c )
      RETURN .F.
   ENDIF
   nParsed := Val( c )
   IF hb_ntos( nParsed ) == c
      n := nParsed
      RETURN .T.
   ENDIF
   RETURN .F.
