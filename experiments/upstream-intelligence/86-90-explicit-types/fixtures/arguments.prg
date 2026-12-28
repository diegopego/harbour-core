DECLARE Receive( OPTIONAL @p AS NUMERIC, OPTIONAL q AS NUMERIC ) AS NUMERIC

PROCEDURE Main()
   LOCAL n AS NUMERIC := 5
   n := "text"
   ? "assignment", n
   n := 5
   ? "absent", Receive()
   ? "explicit", Receive( NIL )
   ? "hole", Receive( , 8 )
   ? "explicit-pair", Receive( NIL, 8 )
   ? "excess", Receive( 1, 2, 3 )
   ? "reference", Receive( @n ), n
   ? "expression", Receive( 2 + 3 )
   ? "alternate", Receive( "text" )
   RETURN

FUNCTION Receive( p AS NUMERIC, q AS NUMERIC )
   IF p == NIL
      RETURN PCount()
   ENDIF
   IF HB_ISNUMERIC( p )
      p += 1
      RETURN p
   ENDIF
   RETURN q
