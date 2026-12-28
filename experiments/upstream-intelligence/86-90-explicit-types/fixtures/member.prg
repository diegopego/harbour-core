#include "hbclass.ch"

PROCEDURE Main()
   LOCAL o := TypedMember()
   LOCAL oError
   o:Value := 7
   ? "accepted", o:Value
   BEGIN SEQUENCE WITH {|e| Break( e ) }
      o:Value := "text"
      ? "assigned", o:Value
   RECOVER USING oError
      ? "refused", oError:SubCode, o:Value
   END SEQUENCE
   RETURN

CREATE CLASS TypedMember
   VAR Value AS NUMERIC
ENDCLASS
