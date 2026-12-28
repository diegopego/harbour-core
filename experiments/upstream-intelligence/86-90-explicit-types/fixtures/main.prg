#include "chain.ch"

PROCEDURE Main()
#ifdef DECLARED
   LOCAL b AS NUMERIC := 1, a AS NUMERIC
#else
   LOCAL b := 1, a
#endif
   ? "b", b
   a := MyFunc( b )
   ? "a", a
   ? "sum", ADD_TWENTY( a )
   RETURN
