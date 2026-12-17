#include "resultado.ch"

FUNCTION Duplo( a, b )
   LOCAL s
   MATCH a AS Resultado
   RAMO Sucesso
      MATCH b AS Resultado
      RAMO Falha
         s := "interno"
      RAMO Sucesso
         s := "ambos"
      END MATCH
   RAMO Falha
      s := "externo"
   END MATCH
   VERIFICAR MATCHES
   RETURN s
