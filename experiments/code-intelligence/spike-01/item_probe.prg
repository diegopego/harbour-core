PROCEDURE Main()
   LOCAL lOk := ItemProbe()
   ? "ARRAY_ALIAS_AND_STRING_LIFETIME", lOk
   IF ! lOk
      ErrorLevel( 1 )
   ENDIF
RETURN
