#include "dominio.ch"

FUNCTION Emitir( numero, total )
   IF total < 0
      RETURN NOVO Situacao Recusado( "invalido" )
   ENDIF
   RETURN NOVO Situacao Aprovado( NOVO Pedido( numero, total ) )
