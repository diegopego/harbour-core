#include "order.ch"
DECLARE NovoPedido() AS HASH OF Pedido

FUNCTION NovoPedido()
   RETURN { "cliente" => { "nome" => "Ana", "preco" => 50 }, ;
            "itens" => { { "preco" => 12 }, { "preco" => 45 } } }

FUNCTION Ler( h AS HASH OF Pedido, n AS NUMERIC )
   RETURN { h[ "cliente" ][ "nome" ], h[ "cliente" ][ "preco" ], ;
            h[ "itens" ][ n ][ "preco" ] }
