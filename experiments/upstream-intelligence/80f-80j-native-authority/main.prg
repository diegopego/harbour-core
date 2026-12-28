PROCEDURE Main()
   LOCAL b, a, other := 1, consumed, ok := .F.
   b := 1
   a := MyFunc( b )
   consumed := a + 20
   OutStd( b, a, consumed, CallerTwo( other ), MyFunc1( -1 ) )
   IF ok
      Unseen()
   ENDIF
   Exercise()
   RETURN

FUNCTION CallerTwo( p )
   RETURN MyFunc( p )

PROCEDURE Unseen()
   OutStd( "unexpected" )
   RETURN
