#pragma ALLOWOBJECTS( ON )
#include "contracts.ch"

FUNCTION Amount( nMode )
   LOCAL m := Money():new( 12.2 ) - Money():new( 7.8 )
   LOCAL h := { "value" => { m } }
   DO CASE
   CASE nMode == 0
      RETURN m:nValue
   CASE nMode == 1
      RETURN m
   CASE nMode == 2
      RETURN h[ "value" ][ 1 ]
   CASE nMode == 3
      m := 5.5
      RETURN m
   ENDCASE
   RETURN iif( nMode == 4, "wrong", NIL )

FUNCTION AsText( x )
   RETURN x

FUNCTION AsFlag( x )
   RETURN x

FUNCTION AsDay( x )
   RETURN x

FUNCTION Once( nCount )
   RETURN ++nCount

FUNCTION FallThrough( lReturn )
   IF lReturn
      RETURN 42
   ENDIF

FUNCTION FailureText( err )
   RETURN err:operation + "/" + hb_ntos( err:subCode ) + "/" + err:description
