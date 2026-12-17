#define PM_EXPLICIT_FIELDS
#include "tipos.ch"

PROCEDURE Main()
   LOCAL valor := 100
   LOCAL x := NOVO Forma Retangulo( 3, 4 )
   MATCH x AS Forma
   RAMO Circulo( valor )
      OutStd( CAMPO( valor ) )
   RAMO Retangulo( valor, h )
      OutStd( valor, CAMPO( valor ) * CAMPO( h ), hb_eol() )
   RAMO Triangulo
   RAMO Vazio
   END MATCH
   VERIFICAR MATCHES
   OutStd( valor, hb_eol() )
   RETURN
