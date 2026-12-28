PROCEDURE Main()
   LOCAL pTwice := @Twice()
   LOCAL pUnused := @Unused()
   OutStd( ValType( pTwice ), ValType( pUnused ), Str( Twice( 21 ) ) )
   RETURN

STATIC FUNCTION Twice( n )
   RETURN n * 2

STATIC FUNCTION Unused()
   RETURN 7
