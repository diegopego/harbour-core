#include "contracts.ch"

PROCEDURE Main()
   LOCAL n AS NUMERIC := "texto"
   LOCAL c AS CHARACTER := "abc"
   LOCAL d AS DATE := 0d20261217
   LOCAL l AS LOGICAL := .T.
   LOCAL bloco := {| x AS NUMERIC | x }

   OutStd( n, CALCULAR c, CALCULAR 5, Eval( bloco, c ), hb_eol() )
   IF l
      n := .F.
      d := "20261217"
   ENDIF
   c := 42
   l := 0
   OutStd( n, d, c, l, hb_eol() )
   RETURN
