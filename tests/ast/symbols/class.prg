#include "hbclass.ch"

CREATE CLASS Caixa
   METHOD Dobrar( n ) INLINE n + 1
ENDCLASS

FUNCTION ViaClasse( n )
   RETURN Caixa():New():Dobrar( n )
