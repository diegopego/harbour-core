DECLARE Cobrar( cliente AS NUMERIC, produto AS NUMERIC, valor AS NUMERIC ) AS NUMERIC

FUNCTION Cobrar( cliente AS NUMERIC, produto AS NUMERIC, valor AS NUMERIC )
   OutStd( cliente, produto, hb_eol() )
   RETURN valor
