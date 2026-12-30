#include "hbclass.ch"
CREATE CLASS ParentR
   METHOD Result() INLINE 3
ENDCLASS
CREATE CLASS ChildR FROM ParentR
   METHOD Result() INLINE ::Super:Result()
ENDCLASS
FUNCTION RunR(o)
   LOCAL v := 1
   LOCAL b := {|| WriteR(@v)}
#ifdef ALT
   RETURN o:Other()
#else
   Eval(b)
   RETURN o:Result()
#endif
STATIC FUNCTION WriteR(z)
   z := 7
   RETURN z
FUNCTION GetReadVar()
   RETURN NIL
