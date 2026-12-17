#include "dominio.ch"

FUNCTION Cobrar( cliente AS ClienteId, produto AS ProdutoId, valor AS Dinheiro )
   OutStd( BASE NUMERICA( cliente ), BASE NUMERICA( produto ), hb_eol() )
   RETURN valor
