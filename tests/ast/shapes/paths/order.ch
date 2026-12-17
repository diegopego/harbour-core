#include "../source/syntax.ch"
DECLARE HASH Pedido KEY "cliente" AS HASH OF Cliente
DECLARE HASH Pedido KEY "itens" AS ARRAY OF HASH OF Item
DECLARE HASH Cliente KEY "nome" AS CHARACTER
DECLARE HASH Cliente KEY "preco" AS NUMERIC
DECLARE HASH Item KEY "preco" AS NUMERIC
