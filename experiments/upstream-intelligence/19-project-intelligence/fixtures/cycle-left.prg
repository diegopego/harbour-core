FUNCTION CycleLeft( lRecurse )
   IF lRecurse
      RETURN CycleRight( .F. )
   ENDIF
   RETURN 1
