// The project keeps these comparison primitives in a separate module.
FUNCTION IgualExato( a, b )
   RETURN a == b

FUNCTION DiferenteExato( a, b )
   RETURN ! IgualExato( a, b )
