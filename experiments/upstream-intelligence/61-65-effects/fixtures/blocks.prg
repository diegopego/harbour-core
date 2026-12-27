PROCEDURE Blocks()
   LOCAL first := Counter()
   LOCAL second := Counter()
   LOCAL aliasB := first
   LOCAL box := { aliasB }
   LOCAL outer := {||
      RETURN {|| Eval( box[ 1 ] ) }
   }
   ? Apply9( first ), Eval( aliasB ), Eval( second ), Eval( Eval( outer ) )
   RETURN

STATIC FUNCTION Counter()
   LOCAL n := 0
   RETURN {|| ++n }

STATIC FUNCTION Apply9( block )
   RETURN Eval( block )

FUNCTION Early( p, flag )
   IF flag
      RETURN p
   ENDIF
   p := 0
   RETURN p

FUNCTION Again( p, n )
   IF n > 0
      RETURN Again( @p, n - 1 )
   ENDIF
   p := 1
   RETURN p
