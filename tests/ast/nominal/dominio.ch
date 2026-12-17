#ifndef DEMO_DOMINIO_CH
#define DEMO_DOMINIO_CH
#include "nominal.ch"
DECLARE TYPE ClienteId AS NUMERIC
DECLARE TYPE ProdutoId AS NUMERIC
DECLARE TYPE Dinheiro AS NUMERIC ADDITIVE
DECLARE Cobrar( cliente AS ClienteId, produto AS ProdutoId, valor AS Dinheiro ) AS Dinheiro
#endif
