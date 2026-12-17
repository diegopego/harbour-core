#include "tipos.ch"
FUNCTION Area( x )
   LOCAL n, s
   MATCH x AS Forma
   RAMO Circulo( raio )
      n := 3.14159265 * raio ^ 2
   RAMO Retangulo( largura, altura )
      n := largura * altura
   RAMO Triangulo( a, b, c )
      s := ( a + b + c ) / 2
      n := Sqrt( s * ( s - a ) * ( s - b ) * ( s - c ) )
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
