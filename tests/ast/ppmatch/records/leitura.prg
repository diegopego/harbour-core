#include "tipos.ch"
FUNCTION Area( x )
   LOCAL n, s
   MATCH x AS Forma
   RAMO Circulo
      n := 3.14159265 * x[ "raio" ] ^ 2
   RAMO Retangulo
      n := x[ "largura" ] * x[ "altura" ]
   RAMO Triangulo
      s := ( x[ "a" ] + x[ "b" ] + x[ "c" ] ) / 2
      n := Sqrt( s * ( s - x[ "a" ] ) * ( s - x[ "b" ] ) * ( s - x[ "c" ] ) )
   RAMO Vazio
      n := 0
   END MATCH
   VERIFICAR MATCHES
   RETURN n

FUNCTION Via( e )
   LOCAL s
   MATCH e AS Entrega
   RAMO Retirada
      s := e[ "loja" ]
   RAMO Cancelada
      s := e[ "motivo" ]
   END MATCH
   VERIFICAR MATCHES
   RETURN s
