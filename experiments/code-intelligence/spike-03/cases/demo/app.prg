#include "bridge.ch"

PROCEDURE Main( cTarget )
   LOCAL n := 7
   LOCAL block := {|| n + 1 }
   OutStd( hb_ntos( Eval( block ) ) + "|" )
   OutStd( hb_ntos( Folded() ) + "|" )
   TWICE Worker
   OutStd( "|" )
   HeaderA()
   HeaderB()
   OutStd( "|" )
   IF ! Empty( cTarget )
      IF hb_IsFunction( cTarget )
         hb_ExecFromArray( cTarget, {} )
      ELSE
         OutStd( "missing" )
      ENDIF
   ENDIF
   RETURN

FUNCTION Folded()
   RETURN IIF( .T., 1, Worker() )

PROCEDURE HeaderA()
   HEADER_TARGET()
   RETURN
