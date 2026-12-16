#include "contracts.ch"

PROCEDURE Main()
   LOCAL n, nCount := 0
   OutStd( hb_ntos( Amount( 0 ) ) + hb_eol() )
   OutStd( hb_ntos( Once( @nCount ) ) + "/" + hb_ntos( nCount ) + hb_eol() )
   OutStd( AsText( "ok" ) + iif( AsFlag( .T. ), "!", "?" ) + DToS( AsDay( 0d20261216 ) ) + hb_eol() )
   OutStd( hb_ntos( FallThrough( .T. ) ) + hb_eol() )
   FOR n := 1 TO 9
      CheckInvalid( n )
   NEXT
   RETURN

STATIC PROCEDURE CheckInvalid( n )
   LOCAL err
   BEGIN SEQUENCE WITH {| e | Break( e ) }
      DO CASE
      CASE n <= 5
         Amount( n )
      CASE n == 6
         AsText( .F. )
      CASE n == 7
         AsFlag( 1 )
      CASE n == 8
         AsDay( "20261216" )
      OTHERWISE
         FallThrough( .F. )
      ENDCASE
      OutStd( "unchecked" + hb_eol() )
   RECOVER USING err
      OutStd( FailureText( err ) + hb_eol() )
   END SEQUENCE
   RETURN
