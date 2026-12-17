FUNCTION Preco( n )
   RETURN n + 100

FUNCTION Geral( n )
   RETURN n + 200

FUNCTION Dobrar( n )
   RETURN n * 2

PROCEDURE Exibir( n )
   OutStd( Dobrar( n ), "Dobrar", hb_eol() )
   RETURN
