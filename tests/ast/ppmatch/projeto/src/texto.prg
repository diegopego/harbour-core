#include "dominio.ch"
#include "loja.ch"

FUNCTION Descrever( estado )
   LOCAL texto
   MATCH estado AS Situacao
   RAMO Aprovado( p )
      texto := "Pedido " + hb_ntos( CAMPO( p )[ "numero" ] )
   RAMO Recusado( erro )
      texto := CAMPO( erro )
   END MATCH
   VERIFICAR MATCHES
   RETURN texto
