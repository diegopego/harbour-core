#ifndef DEMO_STORED_CH
#define DEMO_STORED_CH
#define PM_EXPLICIT_FIELDS
#include "composto.ch"
#include "storage.ch"

RECORD Cliente( nome, idade )
UNION Situacao = Ativo( pessoa ), Suspenso
UNION Resultado = Sucesso( dados ), Falha( motivo )

STORAGE Cliente AS Cliente
STORAGE Cliente nome AS nome
STORAGE Cliente idade AS idade
STORAGE Situacao AS Situacao
STORAGE Situacao Ativo AS Ativo
STORAGE Situacao Ativo pessoa AS pessoa
STORAGE Situacao Suspenso AS Suspenso
STORAGE Resultado AS Resultado
STORAGE Resultado Sucesso AS Sucesso
STORAGE Resultado Sucesso dados AS dados
STORAGE Resultado Falha AS Falha
STORAGE Resultado Falha motivo AS motivo

CONTEM Situacao Ativo( pessoa ) AS Cliente
CONTEM Resultado Sucesso( dados ) AS Situacao
#endif
