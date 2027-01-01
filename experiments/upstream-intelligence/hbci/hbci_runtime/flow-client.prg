PROCEDURE Main( cCLI, cUnit, cInclude, cSelector, cValue, cHbp )
   LOCAL cOut := "", cErr := "", nStatus, cCommand
   IF ( PCount() != 5 .AND. PCount() != 6 ) .OR. ;
      ( !( cSelector == "--at" ) .AND. !( cSelector == "--id" ) )
      ErrorLevel( 2 )
      RETURN
   ENDIF
   cCommand := Quoted( cCLI ) + " flow " + Quoted( cUnit ) + ;
      " --include " + Quoted( cInclude ) + " " + cSelector + " " + Quoted( cValue )
   IF PCount() == 6
      cCommand += " --hbp " + Quoted( cHbp )
   ENDIF
   nStatus := hb_processRun( cCommand, "", @cOut, @cErr )
   OutStd( cOut )
   OutErr( cErr )
   ErrorLevel( nStatus )
   RETURN

STATIC FUNCTION Quoted( cArg )
   RETURN '"' + StrTran( StrTran( cArg, Chr( 92 ), Replicate( Chr( 92 ), 2 ) ), ;
      '"', Chr( 92 ) + '"' ) + '"'
