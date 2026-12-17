#include "loja.ch"

FUNCTION Cobrar( item )
   LOCAL valor
   MATCH item AS Situacao
   RAMO Aprovado( p )
      valor := CAMPO( p )[ "total" ]
   RAMO Recusado
      valor := 0
   END MATCH
   VERIFICAR MATCHES
   RETURN valor
