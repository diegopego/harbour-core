// Trusted compiler output only. Pass the stream after a successful compiler exit.
FUNCTION OnExpression( cPath, bObserver )
   RETURN ReadEvents( cPath, bObserver, .F. )

FUNCTION OnBinding( cPath, bObserver )
   RETURN ReadEvents( cPath, bObserver, .T. )

STATIC FUNCTION ReadEvents( cPath, bObserver, lBindings )
   LOCAL nVersion, hSymbols := { => }, aUses := {}
   LOCAL aLines := hb_ATokens( MemoRead( cPath ), Chr( 10 ) )
   LOCAL hSources := { => }, hExpansions := { => }, aTrees := {}
   LOCAL hEvent, cLine, lStarted := .F., lCommitted := .F.

   FOR EACH cLine IN aLines
      IF Empty( cLine )
         LOOP
      ENDIF
      IF lCommitted .OR. hb_jsonDecode( cLine, @hEvent ) != Len( cLine ) .OR. ;
         ! HB_ISHASH( hEvent ) .OR. ! hb_HHasKey( hEvent, "event" )
         RETURN .F.
      ENDIF
      IF ! lStarted
         nVersion := hb_HGetDef( hEvent, "version", 0 )
         IF !( hEvent[ "event" ] == "begin" ) .OR. ;
            !( nVersion == 2 .OR. ( nVersion == 1 .AND. ! lBindings ) )
            RETURN .F.
         ENDIF
         lStarted := .T.
         LOOP
      ENDIF
      DO CASE
      CASE hEvent[ "event" ] == "source"
         hSources[ hEvent[ "id" ] ] := hEvent
      CASE hEvent[ "event" ] == "expand"
         hExpansions[ hEvent[ "id" ] ] := hEvent
      CASE hEvent[ "event" ] == "expression"
         IF ! lBindings
            AAdd( aTrees, hEvent[ "tree" ] )
         ENDIF
      CASE nVersion == 2 .AND. hEvent[ "event" ] == "declaration"
         IF hb_HHasKey( hSymbols, hEvent[ "symbol" ] )
            RETURN .F.
         ENDIF
         hSymbols[ hEvent[ "symbol" ] ] := hEvent
      CASE nVersion == 2 .AND. hEvent[ "event" ] == "binding"
         IF hEvent[ "symbol" ] != 0 .AND. ! hb_HHasKey( hSymbols, hEvent[ "symbol" ] )
            RETURN .F.
         ENDIF
         IF lBindings
            AAdd( aUses, hEvent )
         ENDIF
      CASE hEvent[ "event" ] == "commit"
         lCommitted := .T.
      OTHERWISE
         RETURN .F.
      ENDCASE
   NEXT
   IF lCommitted
      FOR EACH hEvent IN aUses
         Eval( bObserver, hEvent, hb_HGetDef( hSymbols, hEvent[ "symbol" ], NIL ), hSources )
      NEXT
      FOR EACH hEvent IN aTrees
         Eval( bObserver, hEvent, hSources, hExpansions )
      NEXT
   ENDIF
   RETURN lCommitted
