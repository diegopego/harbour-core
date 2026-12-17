#include "hbclass.ch"
#include "classex.ch"

CREATE CLASS Alternativa
   PROPERTY Valor DEFAULT 11
ENDCLASS

FUNCTION LerAlternativa()
   LOCAL o AS CLASS Alternativa := Alternativa():New()
   RETURN o:FValor
