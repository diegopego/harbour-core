FUNCTION Caller( a, ... )
   LOCAL f := @LocalFn()
   LocalFn( a )
   LocalFn( , NIL )
   LocalFn( a, a )
   LocalFn( @a )
   LocalFn( ... )
   LocalFn( {|| a } )
   DO LocalFn WITH a
   RETURN IIf( .F., LocalFn( a ), a )

STATIC FUNCTION LocalFn( z )
   RETURN z
