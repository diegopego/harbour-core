#ifndef DEMO_DOMINIO_CH
#define DEMO_DOMINIO_CH
#define PM_EXPLICIT_FIELDS
#include "composto.ch"
RECORD Cliente( nome, idade )
UNION Situacao = Ativo( pessoa ), Suspenso
UNION Resultado = Sucesso( dados ), Falha( motivo )
CONTEM Situacao Ativo( pessoa ) AS Cliente
CONTEM Resultado Sucesso( dados ) AS Situacao
#endif
