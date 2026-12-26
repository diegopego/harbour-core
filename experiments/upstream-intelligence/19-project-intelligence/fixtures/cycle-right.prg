FUNCTION CycleRight( lRecurse )
   IF lRecurse
      RETURN CycleLeft( .F. )
   ENDIF
   RETURN 2
