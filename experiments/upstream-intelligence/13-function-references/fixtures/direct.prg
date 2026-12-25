PROCEDURE Main()
   LOCAL nRef := Eval( @Target(), 2 )
   LOCAL nPair := Target( 1 ) + Target( 0 )
   LOCAL nNested := Wrap( Target( 0 ) )
   LOCAL nEdit := Target( 0 )
   Target( 0 )
   OutStd( hb_ntos( nRef + nPair + nNested + nEdit + Later() ) )
   RETURN

STATIC FUNCTION Target( n )
   IF n > 0
      RETURN Target( n - 1 ) + 1
   ENDIF
   RETURN 3

STATIC FUNCTION Other_( n )
   RETURN n + 30

STATIC FUNCTION Wrap( n )
   RETURN n

STATIC FUNCTION Later()
   RETURN Target( 0 )
