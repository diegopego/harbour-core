PROCEDURE Main()
   LOCAL aValues := { 12.2, 7.8 }
   LOCAL h := { "cents" => DifferenceInCents( aValues[ 1 ], aValues[ 2 ] ) }
   OutStd( hb_ntos( h[ "cents" ] ) + hb_eol() )
   RETURN
