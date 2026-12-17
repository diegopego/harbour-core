#include "calls.ch"
DECLARE Dobrar( n AS NUMERIC ) AS NUMERIC

PROCEDURE Main()
   LOCAL n := 3
   LOCAL b := {|| Dobrar( n ) }
   LOCAL f := @Dobrar()
   OutStd( Eval( b ), Eval( f, n ), PRECO DE n, Preco( n ), Loja( n ), Par( 4 ), ViaClasse( 5 ), hb_eol() )
   DO Exibir WITH n
   RETURN

FUNCTION Par( n )
   IF n == 0
      RETURN .T.
   ENDIF
   RETURN Impar( n - 1 )
