#include "hbclass.ch"
STATIC s_deleted := 0

PROCEDURE Main()
   LOCAL a := { CycleWitness():New(), NIL }
   a[ 2 ] := a
   hb_gcAll()
   ? "ROOTED", s_deleted
   IF s_deleted != 0
      ErrorLevel( 1 )
   ENDIF
   a := NIL
   hb_gcAll()
   ? "UNREACHABLE", s_deleted
   IF s_deleted != 1
      ErrorLevel( 2 )
   ENDIF
RETURN

CREATE CLASS CycleWitness
   DESTRUCTOR Destroy()
ENDCLASS

PROCEDURE Destroy() CLASS CycleWitness
   s_deleted++
RETURN
