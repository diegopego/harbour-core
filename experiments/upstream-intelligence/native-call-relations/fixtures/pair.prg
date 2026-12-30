FUNCTION FirstCaller()
   LOCAL u := 1, v := 1
   RETURN Pair( Pair( u, v ), Pair( v, u ) )

FUNCTION SecondCaller( b, a )
   RETURN Pair( b, a )

STATIC FUNCTION Pair( a, b )
   RETURN b + a
