#include "contracts.ch"

DECLARE Produto() AS HASH OF Produto
DECLARE Fornecedor() AS HASH OF Fornecedor

FUNCTION Produto()
   RETURN { "preco" => 12 }

FUNCTION Fornecedor()
   RETURN { "preco" => 45 }
