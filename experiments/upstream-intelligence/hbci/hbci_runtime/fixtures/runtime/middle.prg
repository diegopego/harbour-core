FUNCTION MyFunc( p )
   LOCAL x
   ? "chain-middle-in", p
   x := MyFunc1( p )
   ? "chain-middle-out", x
   RETURN x
