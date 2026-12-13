#include "flow.ch"

PROCEDURE Main()
   LOCAL nItem, oError
   LOCAL hData := { "list" => { 2 + 3 * 4, 0, -1 } }
   LOCAL bApply := {| n | n * 2 }
   BEGIN SEQUENCE
      FOR EACH nItem IN hData[ "list" ]
         IF nItem > 0
            TESTE nItem COM bApply
         ELSEIF nItem == 0
            OutStd( "zero", hb_eol() )
         ELSE
            BREAK "stop"
         ENDIF
      NEXT
   RECOVER USING oError
      OutStd( oError, hb_eol() )
   ALWAYS
      OutStd( "done", hb_eol() )
   END SEQUENCE
   RETURN
