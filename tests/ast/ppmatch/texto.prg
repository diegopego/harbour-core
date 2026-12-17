#include "resultado.ch"

FUNCTION Texto( r )
   LOCAL saida
   MATCH r AS Resultado
   RAMO Sucesso
      saida := r[ "valor" ]
   RAMO Falha
      saida := r[ "erro" ]
   END MATCH
   VERIFICAR MATCHES
   RETURN saida
