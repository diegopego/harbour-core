#include "prices.ch"

FUNCTION Total( hProduto, hFornecedor )
   LOCAL h := hProduto
   RETURN { hProduto[ "preco" ], hFornecedor[ "preco" ], PRECO DE hProduto, h[ "preco" ], "preco" }

FUNCTION Ajuste( hProduto )
   hProduto[ "preco" ] := 20
   RETURN hProduto[ "preco" ]
