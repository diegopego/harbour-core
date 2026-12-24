
#include "modo.ch"

PROCEDURE Main()
   OutStd( VALOR_ATUAL )
   RETURN

#ifdef OWN_WORKER
STATIC FUNCTION Nivel()
   RETURN 4
#endif
