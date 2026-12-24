REQUEST DBF, DBFNTX

PROCEDURE Main()
   LOCAL oError

   dbCreate( "probe.dbf", { { "KEY", "C", 4, 0 } }, "DBFNTX" )
   USE probe VIA "DBFNTX" EXCLUSIVE
   APPEND BLANK
   REPLACE FIELD->KEY WITH "AB"
   INDEX ON FIELD->KEY TO probe
   SEEK "AB"
   ? "DBFNTX " + iif( Found(), "found", "missing" )
   USE

   USE probe VIA "DBF" EXCLUSIVE
   BEGIN SEQUENCE WITH {| oErr | Break( oErr ) }
      SEEK "AB"
      ? "DBF seek returned"
   RECOVER USING oError
      ? "DBF error " + LTrim( Str( oError:GenCode ) )
   END SEQUENCE
   USE
RETURN
