#xtranslate JOIN( <a>, <b> ) => <a><b>

FUNCTION Probe( o )
   LOCAL x := o:Target()
   RETURN JOIN( Tar, get )( 0 ) + Missing( x )

STATIC FUNCTION Target( n )
   RETURN n + 100
