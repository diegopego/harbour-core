PROCEDURE Main()
   LOCAL b := Escape( 3 )
   LOCAL a := Pair( 10 )
   LOCAL c := Pair( 20 )
   LOCAL n := Eval( Nested() )

   OutStd( hb_ntos( Eval( b, 1 ) ) + "," + hb_ntos( Eval( b, 2 ) ) + ";" )
   OutStd( hb_ntos( Eval( a[ 2 ], 1 ) ) + "," + hb_ntos( Eval( c[ 2 ], 1 ) ) + ";" )
   Eval( a[ 1 ], 30 )
   OutStd( hb_ntos( Eval( a[ 2 ], 2 ) ) + "," + hb_ntos( Eval( c[ 2 ], 2 ) ) + ";" )
   Eval( c[ 1 ], 70 )
   OutStd( hb_ntos( Eval( a[ 2 ], 3 ) ) + "," + hb_ntos( Eval( c[ 2 ], 3 ) ) + ";" )
   OutStd( hb_ntos( Eval( n, 2 ) ) )
   RETURN
