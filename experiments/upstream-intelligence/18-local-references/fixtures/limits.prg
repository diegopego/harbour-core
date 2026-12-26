#include "limits.ch"

FUNCTION Limits( seed )
   LOCAL x := seed, b
   x++
   x += seed
   Eval( {| p | p }, @x )
   b := {|| x }
   Eval( {| x | x }, seed )
   TOUCH
   RETURN x
