PROCEDURE Main( cJobs, cOutput )
   LOCAL aJob, aLine, aRows := {}, bRule := {| spelling | spelling == "=" }
   IF cJobs == "worker"
      LintWorker( bRule )
      RETURN
   ENDIF
   FOR EACH aJob IN hb_jsonDecode( MemoRead( cJobs ) )
      aLine := LintCompile( aJob[ 1 ], aJob[ 2 ], bRule )
      IF aLine == NIL
         ErrorLevel( 1 )
         RETURN
      ENDIF
      AAdd( aRows, aLine )
   NEXT
   IF ! hb_MemoWrit( cOutput, hb_jsonEncode( aRows ) )
      ErrorLevel( 1 )
   ENDIF
   RETURN
