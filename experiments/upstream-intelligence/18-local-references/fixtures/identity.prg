FUNCTION Formal( x )
   LOCAL other
   other := x
   RETURN other

FUNCTION LocalOwner( seed )
   LOCAL x := seed, spare, unused
   spare := X
   x := Formal( x )
   RETURN x + spare
