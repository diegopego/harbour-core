#include "calls.ch"

FUNCTION Loja( n )
   RETURN ( PRECO DE n ) + Preco( n ) + ( DOBRO DE n )

STATIC FUNCTION Preco( n )
   IF n == 0
      RETURN 10
   ENDIF
   RETURN Preco( n - 1 ) + 1

FUNCTION Impar( n )
   IF n == 0
      RETURN .F.
   ENDIF
   RETURN Par( n - 1 )
