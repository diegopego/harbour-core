PROCEDURE Main()
   LOCAL a := UP11_A()
   LOCAL b := UP11_B()
   LOCAL c := UP11_A()
   LOCAL d
   UP11_Reset()
   d := UP11_B()
   OutStd( hb_ntos( a[ 1 ] ) + "," + hb_ntos( a[ 2 ] ) + ";" + ;
           hb_ntos( b[ 1 ] ) + "," + hb_ntos( b[ 2 ] ) + ";" + ;
           hb_ntos( c[ 1 ] ) + "," + hb_ntos( c[ 2 ] ) + ";" + ;
           hb_ntos( d[ 1 ] ) + "," + hb_ntos( d[ 2 ] ) + ";" + ;
           hb_ntos( UP11_Shadow( 77 ) ) )
   RETURN
