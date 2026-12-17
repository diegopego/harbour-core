PROCEDURE Main()
   LOCAL a := Emitir( 42, 120 )
   LOCAL b := Emitir( 43, -1 )
   OutStd( Descrever( a ), Cobrar( a ), hb_eol() )
   OutStd( Descrever( b ), Cobrar( b ), hb_eol() )
   RETURN
