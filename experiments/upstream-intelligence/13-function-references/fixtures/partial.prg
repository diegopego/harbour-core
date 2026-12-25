#xtranslate JOIN( <a>, <b> ) => <a><b>
FUNCTION Partial()
   RETURN JOIN( Tar, FRAGMENT )( 0 )

STATIC FUNCTION Target( n )
   RETURN n
