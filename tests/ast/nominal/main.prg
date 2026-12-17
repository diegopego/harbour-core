#include "dominio.ch"

PROCEDURE Main()
   LOCAL cliente AS ClienteId := NOVO ClienteId( 7 )
   LOCAL produto AS ProdutoId := NOVO ProdutoId( 12 )
   LOCAL preco AS Dinheiro := NOVO Dinheiro( 1500 )
   LOCAL taxa AS Dinheiro := NOVO Dinheiro( 25 )
   LOCAL total AS Dinheiro := Cobrar( cliente, produto, preco + taxa )
   LOCAL centavos AS NUMERIC := BASE NUMERICA( total )
   OutStd( ValType( cliente ), ValType( produto ), ValType( total ), centavos, hb_eol() )
   RETURN
