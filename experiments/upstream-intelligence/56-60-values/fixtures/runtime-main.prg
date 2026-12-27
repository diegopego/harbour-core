PROCEDURE RuntimeValues()
   LOCAL b := 1
   LOCAL a := MyFunc( b )
   LOCAL x := MyFunc1( b )
   LOCAL passed := BindingCount( , NIL, 42 )

   OutStd( hb_ntos( b ) + " " + hb_ntos( x ) + " " + hb_ntos( a ) + " " + hb_ntos( a + 20 ) + hb_eol() )
   OutStd( passed + "|" + BindingCount( 1 ) + "|" + ForwardArgs( 1, 2 ) + hb_eol() )
   RETURN

STATIC FUNCTION BindingCount( p, q, ... )
   RETURN hb_ntos( PCount() ) + ":" + ValType( p ) + ":" + ValType( q )

STATIC FUNCTION ForwardArgs( ... )
   RETURN BindingCount( ... )
