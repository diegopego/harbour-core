REQUEST DBFCDX

PROCEDURE Main()
   LOCAL cFile := "probe"
   dbCreate( cFile, { { "K", "C", 3, 0 } }, "DBFCDX", .T., "SPIKE" )
   dbAppend()
   FIELD->K := "AAA"
   dbAppend()
   FIELD->K := "CCC"
   INDEX ON FIELD->K TAG keytag
   SEEK "BBB" SOFTSEEK
   ? "SOFT", Found(), FIELD->K
   IF Found() .OR. FIELD->K != "CCC"
      ErrorLevel( 1 )
   ENDIF
   SEEK "AAA"
   ? "EXACT", Found(), FIELD->K
   IF ! Found() .OR. FIELD->K != "AAA"
      ErrorLevel( 2 )
   ENDIF
   dbCloseArea()
RETURN
