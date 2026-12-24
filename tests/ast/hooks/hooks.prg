// Trusted compiler output only. Pass the stream after a successful compiler exit.
FUNCTION OnExpression( cPath, bObserver )
   RETURN ReadEvents( cPath, bObserver, .F. )

FUNCTION OnBinding( cPath, bObserver )
   RETURN ReadEvents( cPath, bObserver, .T. )

FUNCTION ReadRoutines( cPath, hModule )
   RETURN ReadEvents( cPath, NIL, .F., hModule )

STATIC FUNCTION ReadEvents( cPath, bObserver, lBindings, hModule )
   LOCAL hRoutines := { => }, aCalls := {}, lProject := HB_ISHASH( hModule )
   LOCAL nVersion, hSymbols := { => }, aUses := {}
   LOCAL aLines := hb_ATokens( MemoRead( cPath ), Chr( 10 ) )
   LOCAL hSources := { => }, hExpansions := { => }, aTrees := {}
   LOCAL hEvent, cLine, lStarted := .F., lCommitted := .F.

   IF lProject
      hModule[ "syntax" ] := {}
      hModule[ "roles" ] := {}
      hModule[ "inputs" ] := {}
   ENDIF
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
            !( nVersion == 7 .OR. nVersion == 6 .OR. nVersion == 5 .OR. nVersion == 4 .OR. nVersion == 3 .OR. ( ! lProject .AND. ;
               ( nVersion == 2 .OR. ( nVersion == 1 .AND. ! lBindings ) ) ) )
            RETURN .F.
         ENDIF
         lStarted := .T.
         LOOP
      ENDIF
      DO CASE
      CASE nVersion >= 6 .AND. hEvent[ "event" ] == "syntax"
         IF lProject
            AAdd( hModule[ "syntax" ], hEvent )
         ENDIF
      CASE nVersion >= 6 .AND. hEvent[ "event" ] == "clock"
         IF lProject
            hModule[ "clock" ] := .T.
         ENDIF
      CASE nVersion >= 5 .AND. hEvent[ "event" ] == "input"
         IF lProject
            AAdd( hModule[ "inputs" ], hEvent[ "file" ] )
         ENDIF
      CASE hEvent[ "event" ] == "source"
         hSources[ hEvent[ "id" ] ] := hEvent
      CASE hEvent[ "event" ] == "expand"
         hExpansions[ hEvent[ "id" ] ] := hEvent
      CASE hEvent[ "event" ] == "expression"
         IF ! lBindings .AND. ! lProject
            AAdd( aTrees, hEvent[ "tree" ] )
         ENDIF
      CASE nVersion >= 2 .AND. hEvent[ "event" ] == "declaration"
         IF hb_HHasKey( hSymbols, hEvent[ "symbol" ] )
            RETURN .F.
         ENDIF
         hSymbols[ hEvent[ "symbol" ] ] := hEvent
      CASE nVersion >= 2 .AND. hEvent[ "event" ] == "binding"
         IF hEvent[ "symbol" ] != 0 .AND. ! hb_HHasKey( hSymbols, hEvent[ "symbol" ] )
            RETURN .F.
         ENDIF
         IF lBindings
            AAdd( aUses, hEvent )
         ENDIF
      CASE nVersion >= 7 .AND. hEvent[ "event" ] == "discardedBinding"
         IF hEvent[ "symbol" ] != 0 .AND. ! hb_HHasKey( hSymbols, hEvent[ "symbol" ] )
            RETURN .F.
         ENDIF
         IF lBindings
            AAdd( aUses, hEvent )
         ENDIF
      CASE nVersion >= 3 .AND. hEvent[ "event" ] == "routine"
         IF hb_HHasKey( hRoutines, hEvent[ "slot" ] )
            RETURN .F.
         ENDIF
         hRoutines[ hEvent[ "slot" ] ] := hEvent
      CASE nVersion >= 3 .AND. hEvent[ "event" ] == "routineUse"
         AAdd( aCalls, hEvent )
      CASE nVersion >= 4 .AND. hEvent[ "event" ] == "role"
         IF lProject
            AAdd( hModule[ "roles" ], hEvent )
         ENDIF
      CASE hEvent[ "event" ] == "commit"
         lCommitted := .T.
      OTHERWISE
         RETURN .F.
      ENDCASE
   NEXT
   IF lCommitted
      FOR EACH hEvent IN aCalls
         IF ! hb_HHasKey( hRoutines, hEvent[ "slot" ] )
            RETURN .F.
         ENDIF
      NEXT
      IF lProject
         hModule[ "routines" ] := hRoutines
         hModule[ "calls" ] := aCalls
         hModule[ "sources" ] := hSources
      ENDIF
      FOR EACH hEvent IN aUses
         Eval( bObserver, hEvent, hb_HGetDef( hSymbols, hEvent[ "symbol" ], NIL ), hSources )
      NEXT
      FOR EACH hEvent IN aTrees
         Eval( bObserver, hEvent, hSources, hExpansions )
      NEXT
   ENDIF
   RETURN lCommitted
