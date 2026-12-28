#include "chain.ch"

#ifdef DECLARED
FUNCTION MyFunc( p AS NUMERIC )
   LOCAL x AS NUMERIC
#else
FUNCTION MyFunc( p )
   LOCAL x
#endif
   x := MyFunc1( p )
   RETURN x
