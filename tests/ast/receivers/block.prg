#include "hbclass.ch"

CREATE CLASS Leitor
   METHOD Ler() INLINE 10
ENDCLASS

CREATE CLASS Outro
   METHOD Ler() INLINE 20
ENDCLASS

PROCEDURE Main()
   LOCAL leitorAtual AS CLASS Leitor := Leitor():New()
   LOCAL outroAtual AS CLASS Outro := Outro():New()
   LOCAL capturado := {|| leitorAtual:Ler() }
   LOCAL oculto := {| leitorAtual | leitorAtual:Ler() }
   LOCAL explicito := {| leitorAtual AS CLASS Outro | leitorAtual:Ler() }
   LOCAL longo := {| n, x AS CLASS Outro |
      RETURN n + x:Ler()
   }
   OutStd( Eval( capturado ), Eval( oculto, outroAtual ), ;
           Eval( explicito, outroAtual ), Eval( longo, 1, outroAtual ), ;
           leitorAtual:Ler(), Eval( explicito, leitorAtual ), hb_eol() )
   RETURN
