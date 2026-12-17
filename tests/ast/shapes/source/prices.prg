#include "contracts.ch"
#include "prices.ch"

FUNCTION Total( hProduto AS HASH OF Produto, hFornecedor AS HASH OF Fornecedor )
   LOCAL h := hProduto
   RETURN { hProduto[ "preco" ], hFornecedor[ "preco" ], PRECO DE hProduto, h[ "preco" ], "preco" }

FUNCTION Ajuste( hProduto AS HASH OF Produto )
   hProduto[ "preco" ] := 20
   RETURN hProduto[ "preco" ]
