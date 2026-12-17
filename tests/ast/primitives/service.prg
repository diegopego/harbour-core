#include "contracts.ch"

FUNCTION Total( valor AS NUMERIC )
   IF ValType( valor ) == "C"
      RETURN "invalido"
   ENDIF
   RETURN valor
