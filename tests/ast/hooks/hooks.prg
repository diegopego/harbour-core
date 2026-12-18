// Trusted compiler output only. Pass the stream after a successful compiler exit.
FUNCTION OnExpression( cPath, bObserver )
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
         IF hEvent[ "event" ] != "begin" .OR. hb_HGetDef( hEvent, "version", 0 ) != 1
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
         AAdd( aTrees, hEvent[ "tree" ] )
      CASE hEvent[ "event" ] == "commit"
         lCommitted := .T.
      OTHERWISE
         RETURN .F.
      ENDCASE
   NEXT
   IF lCommitted
      FOR EACH hEvent IN aTrees
         Eval( bObserver, hEvent, hSources, hExpansions )
      NEXT
   ENDIF
   RETURN lCommitted
