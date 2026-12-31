#include "route.ch"
FUNCTION MyFunc( p )
   LOCAL ref := @MyFunc1()
#ifdef CHANGE
   RETURN Alternate( p )
#else
   RETURN MyFunc1( p ) + MyFunc1( p )
#endif

FUNCTION Other()
   RETURN MyFunc1( 0 )
