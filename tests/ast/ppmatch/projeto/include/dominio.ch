#ifndef LOJA_DOMINIO_CH
#define LOJA_DOMINIO_CH
#include "registro.ch"

RECORD Pedido( numero, total )
UNION Situacao = Aprovado( pedido ), Recusado( motivo )

#endif
