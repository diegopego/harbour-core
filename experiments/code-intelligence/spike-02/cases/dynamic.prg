PROCEDURE Main( cName )
   OutStd( hb_ntos( Worker() ) + "|" )
   IF hb_IsFunction( cName )
      OutStd( hb_ntos( hb_ExecFromArray( cName, {} ) ) )
   ELSE
      OutStd( "missing" )
   ENDIF
   RETURN

FUNCTION Worker()
   RETURN 42
