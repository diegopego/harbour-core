#include "shared.ch"

FUNCTION Alpha( n )
   LOCAL nCount := STEP
   LOCAL bCapture := {|| nCount }
   LOCAL pBeta := @Beta()
   IF n > 0
      nCount += Beta( n )
   ENDIF
RETURN { Eval( bCapture ), pBeta, LocalOnly( nCount ) }

STATIC FUNCTION LocalOnly( n )
RETURN n + 1
