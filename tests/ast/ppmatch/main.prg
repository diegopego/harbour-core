#include "resultado.ch"

PROCEDURE Main()
   LOCAL a := NOVO Resultado Sucesso( "ok" )
   LOCAL b := NOVO Resultado Falha( "erro" )
   OutStd( Texto( a ), Texto( b ), hb_eol() )
   OutStd( Duplo( a, a ), Duplo( a, b ), Duplo( b, a ), hb_eol() )
   RETURN
