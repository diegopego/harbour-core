/* Experimental Linux client for the installed HBCI process interface. */

PROCEDURE Main( cCLI, cProject, cState, cProfile, cDirection, cName, cDepth, cValue, cHistory, cLimit )
   LOCAL aPrefix, aQuery, hPage, hEdge
   LOCAL lValue, cSchema, hResult, lEffects := cDirection == "effects"
   LOCAL nOffset := 0, nSnapshot := NIL, aRecords := {}, cError

   IF PCount() < 6 .OR. Empty( cName )
      Fail( 2, "usage: client hbci project state profile direction name [depth]" )
   ENDIF
   lValue := cDirection == "forward" .OR. cDirection == "backward"
   cSchema := iif( lValue, "hbci.value-flow", "hbci.call-graph" )
   hb_default( @cDepth, iif( lValue, "32", "1" ) )
   hb_default( @cLimit, iif( lValue, "25", "1" ) )
   aPrefix := { cCLI, "--project=" + cProject, "--state-dir=" + cState, "--profile=" + cProfile }
   aQuery := { iif( lValue, "value-flow", "call-graph" ), "--direction=" + cDirection, ;
      "--name=" + cName, "--depth=" + cDepth, "--details", "--limit=" + cLimit }
   IF cDirection == "audit"
      IF PCount() != 7
         Fail( 2, "audit unit name" )
      ENDIF
      aQuery := { "audit", "--unit=" + cName, "--name=" + cDepth }
      hPage := ReadPage( aPrefix, aQuery, 0, NIL, "hbci.audit" )
      IF ! HB_ISARRAY( hb_HGetDef( hPage, "rows", NIL ) ) .OR. ;
         ! HB_ISARRAY( hb_HGetDef( hPage, "gaps", NIL ) )
         Fail( 5, "incomplete audit" )
      ENDIF
      OutStd( hb_jsonEncode( hPage ) + hb_eol() )
      RETURN
   ENDIF
   IF cDirection == "rename"
      IF PCount() != 9
         Fail( 2, "rename file line column replacement" )
      ENDIF
      aQuery := { "rename", "--at", cName, cDepth, cValue, "--to=" + cHistory }
      hPage := ReadPage( aPrefix, aQuery, 0, NIL, "hbci.rename" )
      IF ! HB_ISSTRING( hb_HGetDef( hPage, "decision", NIL ) ) .OR. ;
         hb_HGetDef( hPage, "next_offset", NIL ) != NIL
         Fail( 5, "incomplete proposal" )
      ENDIF
      OutStd( hb_jsonEncode( hPage ) + hb_eol() )
      RETURN
   ENDIF
   IF cDirection == "dispatch" .OR. cDirection == "dispatch-details"
      cSchema := "hbci.dispatch"
      aQuery := { "dispatch", "--name=" + cName, "--limit=" + cLimit }
      IF cDirection == "dispatch-details"
         AAdd( aQuery, "--details" )
      ENDIF
      IF ! Empty( cValue )
         AAdd( aQuery, "--evidence=" + cValue )
      ENDIF
   ENDIF
   IF lEffects
      cSchema := "hbci.effects"
      aQuery := { "effects", "--name=" + cName, "--limit=" + cLimit }
      IF ! Empty( cValue )
         AAdd( aQuery, "--effect=" + cValue )
      ENDIF
   ENDIF
   IF lValue .AND. ! Empty( cValue )
      AAdd( aQuery, "--value=" + cValue )
   ENDIF
   IF ! Empty( cHistory )
      AAdd( aQuery, "--snapshot=" + cHistory )
   ENDIF

   DO WHILE .T.
      hPage := ReadPage( aPrefix, aQuery, nOffset, nSnapshot, cSchema )
      SWITCH hPage[ "state" ]
      CASE "current"
      CASE "historical"
         EXIT
      CASE "unknown_symbol"
      CASE "unknown_value"
         Fail( 3, hPage[ "state" ] )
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
   hResult := { "snapshot" => nSnapshot, "truncated" => hPage[ "truncated" ], "rows" => aRecords }
   IF lValue .OR. lEffects .OR. cSchema == "hbci.dispatch"
      hResult[ "schema" ] := cSchema
      hResult[ "version" ] := hPage[ "version" ]
      hResult[ "state" ] := hPage[ "state" ]
      hResult[ "entry" ] := hPage[ "entry" ]
      hResult[ "gaps" ] := hPage[ "gaps" ]
      hResult[ "gaps_observed" ] := hPage[ "gaps_observed" ]
   ELSE
      hResult[ "root" ] := hPage[ "root" ]
   ENDIF
   OutStd( hb_jsonEncode( hResult ) + hb_eol() )
   RETURN

STATIC FUNCTION ReadPage( aPrefix, aQuery, nOffset, nSnapshot, cSchema )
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
   IF hb_HGetDef( hResult, "schema", "" ) != cSchema .OR. ;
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
