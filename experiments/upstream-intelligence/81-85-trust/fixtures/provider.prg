#include "shared.ch"

FUNCTION ReadBoundary( cField )
   LOCAL nField := FieldPos( cField )
   IF nField == 0
      RETURN NIL
   ENDIF
   RETURN FieldGet( nField ) + TRUST_VERSION - 1

FUNCTION MakeBoundary()
   // Constant reviewed input. Never accept source or HRB from caller.
   RETURN hb_compileFromBuf( "FUNCTION TrustGenerated()" + hb_eol() + "RETURN 13", ;
      "harbour", "-n", "-q2" )

FUNCTION HeaderBoundary()
   RETURN TRUST_MARKER

FUNCTION MacroBoundary()
   LOCAL cExpression := "trustRuntimeMarker"
   PRIVATE trustRuntimeMarker := 13
   RETURN &( cExpression )
