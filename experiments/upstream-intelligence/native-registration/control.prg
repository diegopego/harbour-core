#include "hbclass.ch"
PROCEDURE Main( cMode )
   LOCAL o
   IF cMode == "run"
      o := Pebble()
      OutStd( o:Mark() )
   ELSEIF cMode == "create"
      Pebble()
   ENDIF
   RETURN

CREATE CLASS Pebble
#ifdef FLIP
   MESSAGE Mark EXTERN Indigo
#else
   MESSAGE Mark EXTERN Ochre
#endif
ENDCLASS

CREATE CLASS Mist
   MESSAGE Mark EXTERN Indigo
ENDCLASS

STATIC FUNCTION Ochre()
   RETURN "O"
STATIC FUNCTION Indigo()
   RETURN "I"
FUNCTION Mark()
   RETURN "M"
FUNCTION Hold()
   RETURN @Mark()
FUNCTION Unknown( o )
   RETURN o:Mark()
