#include "dominio.ch"

FUNCTION Descrever( res )
   LOCAL situacaoAtual, texto
   MATCH res AS Resultado
   RAMO Sucesso( MATCH situacaoAtual AS Situacao )
      RAMO Ativo( Cliente( nome, idade ) )
         texto := CAMPO( nome ) + " " + hb_ntos( CAMPO( idade ) )
      RAMO Suspenso
         texto := "suspenso"
      END MATCH
   RAMO Falha( motivo )
      texto := CAMPO( motivo )
   END MATCH
   VERIFICAR MATCHES
   RETURN texto
