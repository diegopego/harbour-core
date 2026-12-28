PROCEDURE Main( cCLI, cRoot, cManifest, cQuery )
   LOCAL cBody := "", cError := "", nStatus

   IF PCount() != 4
      QUIT
   ENDIF
   nStatus := hb_processRun( Quote( cCLI ) + " " + Quote( cRoot ) + " " + ;
      Quote( cManifest ) + " " + Quote( cQuery ), "", @cBody, @cError )
   IF nStatus != 0
      OutErr( cError )
      ErrorLevel( 2 )
   ELSE
      OutStd( cBody )
   ENDIF
   RETURN

STATIC FUNCTION Quote( cArg )
   // hb_processRun tokenizes the command directly on Unix.
   RETURN '"' + StrTran( StrTran( cArg, Chr( 92 ), Replicate( Chr( 92 ), 2 ) ), ;
      '"', Chr( 92 ) + '"' ) + '"'
