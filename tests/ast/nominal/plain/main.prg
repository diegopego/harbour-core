DECLARE Cobrar( cliente AS NUMERIC, produto AS NUMERIC, valor AS NUMERIC ) AS NUMERIC

PROCEDURE Main()
   LOCAL cliente AS NUMERIC := 7
   LOCAL produto AS NUMERIC := 12
   LOCAL preco AS NUMERIC := 1500
   LOCAL taxa AS NUMERIC := 25
   LOCAL total AS NUMERIC := Cobrar( cliente, produto, preco + taxa )
   LOCAL centavos AS NUMERIC := total
   OutStd( ValType( cliente ), ValType( produto ), ValType( total ), centavos, hb_eol() )
   RETURN
