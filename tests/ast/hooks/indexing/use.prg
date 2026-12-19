PROCEDURE Main()
   LOCAL err
   BEGIN SEQUENCE WITH {|e| Break( e ) }
      ReadText( 3 )
   RECOVER USING err
      OutStd( hb_ntos( err:subCode ) )
   END SEQUENCE
   EnableText()
   ReadText( 3 )
   RETURN

PROCEDURE ReadText( n )
   LOCAL i := 2
   LOCAL b := {|| "abc"[ n ] }
   OutStd( "abc"[ i ], Eval( b ) )
   RETURN
