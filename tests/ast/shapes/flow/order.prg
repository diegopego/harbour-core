FUNCTION Pedido()
   LOCAL p := CriarProduto()
   LOCAL outro := p
   RETURN Calcular( Repassar( outro ), CriarServico() )

STATIC FUNCTION Repassar( h )
   RETURN h
