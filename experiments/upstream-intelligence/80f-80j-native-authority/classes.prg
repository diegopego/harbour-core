#include "hbclass.ch"
PROCEDURE Main()
   LOCAL o := Middle():New(), c := Child():New()
   OutStd( o:Result(), c:Result(), Result() )
   RETURN
CREATE CLASS Parent
   METHOD Result() INLINE 5
ENDCLASS
CREATE CLASS Middle INHERIT Parent
ENDCLASS
CREATE CLASS Child INHERIT Middle
   METHOD Result()
ENDCLASS
METHOD Result() CLASS Child
   RETURN ::Super:Result() + 1
FUNCTION Result()
   RETURN 99
