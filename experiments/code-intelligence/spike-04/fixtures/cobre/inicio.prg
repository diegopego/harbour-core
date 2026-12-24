#include "rotas.ch"

PROCEDURE Main()
   OutStd( VALOR_ATUAL )
   RETURN

#ifdef OWN_WORKER
STATIC FUNCTION Camada()
   RETURN 4
#endif
