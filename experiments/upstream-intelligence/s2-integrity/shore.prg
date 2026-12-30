FUNCTION Shore( wave, mist )
   LOCAL rock := Cove( wave )
   Cove( mist )
   RETURN Cove( Cove( wave ) ) + Cove( mist )
STATIC FUNCTION Cove( surf )
   RETURN surf
FUNCTION Sand( wind )
   RETURN Cove( wind )
FUNCTION Jetty( a, b )
   RETURN Dock( a, b )
STATIC FUNCTION Dock( east, west )
   RETURN east + west
