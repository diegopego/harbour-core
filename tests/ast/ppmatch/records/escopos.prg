#include "tipos.ch"

PROCEDURE Main()
   LOCAL p := NOVO Forma Circulo( 2 )
   LOCAL q := NOVO Forma Circulo( 7 )
   LOCAL r := NOVO Forma Retangulo( 3, 4 )
   OutStd( Calcular( p, q ), Calcular( r, q ), hb_eol() )
   RETURN

FUNCTION Calcular( x, y )
   LOCAL valor := 100, n := 0
   MATCH x AS Forma
   RAMO Circulo( valor )
      n := valor
      MATCH y AS Forma
      RAMO Circulo( valor )
         n += valor
      RAMO Retangulo( valor, h )
         n += valor * h
      RAMO Triangulo
      RAMO Vazio
      END MATCH
      n += valor
   RAMO Retangulo( valor, h )
      n := valor * h
   RAMO Triangulo
   RAMO Vazio
      n := valor
   END MATCH
   VERIFICAR MATCHES
   RETURN n + valor
