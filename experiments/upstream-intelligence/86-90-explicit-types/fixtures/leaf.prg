#include "chain.ch"

#ifdef DECLARED
FUNCTION MyFunc1( p AS NUMERIC )
#else
FUNCTION MyFunc1( p )
#endif
#ifdef MUTANT
   IF p == NIL
      RETURN NIL
   ENDIF
   RETURN BAD_RESULT
#else
   RETURN p + 1
#endif
