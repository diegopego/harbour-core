FUNCTION Consulta()
   LOCAL h := NovoPedido()
   RETURN Ler( Repassar( h ), 2 )

STATIC FUNCTION Repassar( x )
   RETURN x
