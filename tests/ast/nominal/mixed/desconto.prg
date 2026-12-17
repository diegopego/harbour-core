#include "api.ch"
#include "regra.ch"
DECLARE Politica Limitar( n )
FUNCTION Desconto( taxa AS Percentual )
   LOCAL o AS CLASS Politica := Politica():New()
   LOCAL valor AS NUMERIC := BASE NUMERICA( taxa )
   LOCAL ajustado := APLICARREGRA( o, valor )
   RETURN VALIDAR Percentual( ajustado )
