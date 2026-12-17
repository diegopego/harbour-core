#include "api.ch"

PROCEDURE Main()
   LOCAL inicio AS Percentual := NOVO Percentual( 0 )
   LOCAL fim AS Percentual := Cotar( NOVO Percentual( 100 ) )
   LOCAL frio AS Temperatura := NOVO Temperatura( -10 )
   OutStd( BASE NUMERICA( inicio ), BASE NUMERICA( fim ), BASE NUMERICA( frio ), hb_eol() )
   Testar( 0 )
   Testar( 100 )
   Testar( 12.5 )
   Testar( -1 )
   Testar( 101 )
   Testar( "50" )
   Testar( NIL )
   RETURN

STATIC PROCEDURE Testar( entrada )
   LOCAL contador AS NUMERIC := 0
   LOCAL taxa AS Percentual
   LOCAL erro
   BEGIN SEQUENCE
      taxa := Cotar( VALIDAR Percentual( Ler( entrada, @contador ) ) )
      OutStd( "ok", BASE NUMERICA( taxa ), contador, hb_eol() )
   RECOVER USING erro
      OutStd( "erro", erro, contador, hb_eol() )
   END SEQUENCE
   RETURN

STATIC FUNCTION Ler( valor, contador AS NUMERIC )
   contador := contador + 1
   RETURN valor
