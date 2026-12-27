#include "controls.ch"

FUNCTION Independent()
   LOCAL a := DoubleValue( 10 )
   LOCAL b := DoubleValue( 20 )
   RETURN a + b

STATIC FUNCTION DoubleValue( n )
   RETURN n * 2

FUNCTION Repeated()
   RETURN DoubleValue( 1 ) + DoubleValue( DoubleValue( 2 ) ) + VIA_CH( 3 )

FUNCTION Overwrite()
   LOCAL x := 10
   x := 20
   RETURN x

FUNCTION Branches( flag, n )
   LOCAL x := 3
   IF flag
      x := 5
   ELSE
      x := 7
   ENDIF
   DO WHILE n > 0
      x := x + 2
      n := n - 1
   ENDDO
   IF flag
      RETURN x * 2
   ENDIF
   RETURN x + 4

FUNCTION Dead()
   IF .F.
      RETURN 99
   ENDIF
   RETURN 2 + 3

FUNCTION Binding()
   LOCAL x := 9
   RETURN Receive( , NIL, @x, @DoubleValue(), {|v| v }, 6 )

STATIC FUNCTION Receive( first, second, ref, target, block, ... )
   RETURN PCount() + Eval( block, target, first, second, ref )

FUNCTION Trailing()
   RETURN Pair( 8 )

STATIC FUNCTION Pair( a, b )
   RETURN a + b

FUNCTION Recursive( n )
   IF n > 0
      RETURN Mutual( n - 1 )
   ENDIF
   RETURN n

STATIC FUNCTION Mutual( n )
   RETURN Recursive( n )

FUNCTION SelfRecursive( n )
   IF n > 0
      RETURN SelfRecursive( n - 1 )
   ENDIF
   RETURN n
