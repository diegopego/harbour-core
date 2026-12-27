/* Experimental Linux client for the installed HBCI process interface. */

PROCEDURE Main( cCLI, cProject, cState, cProfile, cDirection, cName, cDepth )
   LOCAL aPrefix, aQuery, hPage, hEdge
   LOCAL nOffset := 0, nSnapshot := NIL, aRecords := {}, cError

   IF PCount() < 6 .OR. Empty( cName )
      Fail( 2, "usage: client hbci project state profile direction name [depth]" )
   ENDIF
   hb_default( @cDepth, "1" )
   aPrefix := { cCLI, "--project=" + cProject, "--state-dir=" + cState, "--profile=" + cProfile }
   aQuery := { "call-graph", "--direction=" + cDirection, "--name=" + cName, ;
      "--depth=" + cDepth, "--details", "--limit=1" }

   DO WHILE .T.
      hPage := ReadPage( aPrefix, aQuery, nOffset, nSnapshot )
      SWITCH hPage[ "state" ]
      CASE "current"
         EXIT
      CASE "unknown_symbol"
         Fail( 3, "unknown_symbol" )
         EXIT
      OTHERWISE
         cError := hPage[ "state" ]
         Fail( 4, cError )
      ENDSWITCH
      IF ! HB_ISNUMERIC( hPage[ "snapshot" ] ) .OR. ! HB_ISARRAY( hPage[ "rows" ] )
         Fail( 5, "invalid graph page" )
      ENDIF
      IF nSnapshot != NIL .AND. nSnapshot != hPage[ "snapshot" ]
         Fail( 4, "snapshot changed" )
      ENDIF
      nSnapshot := hPage[ "snapshot" ]
      FOR EACH hEdge IN hPage[ "rows" ]
         AAdd( aRecords, hEdge )
      NEXT
      IF hPage[ "next_offset" ] == NIL
         EXIT
      ENDIF
      IF ! HB_ISNUMERIC( hPage[ "next_offset" ] ) .OR. hPage[ "next_offset" ] <= nOffset
         Fail( 5, "invalid pagination" )
      ENDIF
      nOffset := hPage[ "next_offset" ]
   ENDDO
   OutStd( hb_jsonEncode( { "snapshot" => nSnapshot, "root" => hPage[ "root" ], ;
      "truncated" => hPage[ "truncated" ], "rows" => aRecords } ) + hb_eol() )
   RETURN

STATIC FUNCTION ReadPage( aPrefix, aQuery, nOffset, nSnapshot )
   LOCAL cCommand := "", cArg, cBody := "", cError := "", hResult
   LOCAL nCode, nRead
   FOR EACH cArg IN aPrefix
      cCommand += " " + QuoteArgument( cArg )
   NEXT
   FOR EACH cArg IN aQuery
      cCommand += " " + QuoteArgument( cArg )
   NEXT
   cCommand += " --offset=" + hb_ntos( nOffset )
   IF nSnapshot != NIL
      cCommand += " --expect-snapshot=" + hb_ntos( nSnapshot )
   ENDIF
   nCode := hb_processRun( LTrim( cCommand ), "", @cBody, @cError )
   IF nCode != 0
      Fail( 6, "hbci exit " + hb_ntos( nCode ) + " " + cError )
   ENDIF
   nRead := hb_jsonDecode( cBody, @hResult )
   IF nRead <= 0 .OR. ! HB_ISHASH( hResult )
      Fail( 5, "invalid JSON" )
   ENDIF
   IF hb_HGetDef( hResult, "schema", "" ) != "hbci.call-graph" .OR. ;
      hb_HGetDef( hResult, "version", NIL ) != 1 .OR. ;
      ! HB_ISSTRING( hb_HGetDef( hResult, "state", NIL ) )
      Fail( 5, "incompatible JSON interface" )
   ENDIF
   RETURN hResult

STATIC FUNCTION QuoteArgument( cArg )
   LOCAL cSlash := Chr( 92 ), cQuote := Chr( 34 )
   IF Chr( 0 ) $ cArg
      Fail( 2, "NUL in argument" )
   ENDIF
   RETURN cQuote + StrTran( StrTran( cArg, cSlash, cSlash + cSlash ), cQuote, cSlash + cQuote ) + cQuote

STATIC PROCEDURE Fail( nCode, cMessage )
   OutErr( cMessage + hb_eol() )
   ErrorLevel( nCode )
   QUIT
