#include "types.ch"

PROCEDURE Main()
   LOCAL a AS CLASS Leitor := Leitor():New()
   LOCAL b AS CLASS Outro := Outro():New()
   LOCAL c AS CLASS Especial := Especial():New()
   LOCAL bloco := {| x AS CLASS Outro | x:Ler() }
   LOCAL trocado := {| x AS CLASS Outro | x:Ler() }
   LOCAL longo := {| n, x AS CLASS Outro |
      RETURN n + x:Ler()
   }

   OutStd( Eval( trocado, b ), hb_eol() )
   trocado := {| x AS CLASS Leitor | x:Ler() }
   OutStd( Consulta( 1, a ), Consulta( 1, b ), Herdado( c ), hb_eol() )
   OutStd( Eval( bloco, a ), Eval( bloco, b ), Eval( trocado, a ), hb_eol() )
   OutStd( Eval( {| x AS CLASS Outro | x:Ler() }, a ), Eval( longo, 2, b ), hb_eol() )
   RETURN
