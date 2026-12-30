PROCEDURE Main()
   LOCAL b := 1
   LOCAL a := MyFunc( b )
   ? a + 20
   RETURN

STATIC FUNCTION MyFunc( p )
   LOCAL x := MyFunc1( p )
   RETURN x

STATIC FUNCTION MyFunc1( p )
   RETURN p + 1
