#include "branch.ch"

FUNCTION LiveUnit( xValue )
#ifdef EXTRA
   Consume( xValue )
#endif
#if HB17_USE
   Consume( xValue )
#endif
   RETURN xValue

FUNCTION Homonym( xValue )
   RETURN xValue
