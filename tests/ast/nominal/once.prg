#include "dominio.ch"

DECLARE Proximo( contador AS NUMERIC ) AS NUMERIC

PROCEDURE Main()
   LOCAL contador AS NUMERIC := 0
   LOCAL cliente AS ClienteId := NOVO ClienteId( Proximo( @contador ) )
   LOCAL numero AS NUMERIC := BASE NUMERICA( cliente )
   OutStd( contador, numero, hb_eol() )
   RETURN

STATIC FUNCTION Proximo( contador AS NUMERIC )
   contador := contador + 1
   RETURN contador
