#include "app.ch"

PROCEDURE Main()
   LOCAL nResult := Combine( 18, 12 )

#ifdef AUDIT
   Audit( nResult )
#else
   Display( nResult )
#endif
#if APP_BUILD == 2
   BuildTwo()
#endif
   RETURN

STATIC PROCEDURE Display( nResult )
   ? nResult + APP_BONUS
   RETURN

STATIC PROCEDURE Audit( nResult )
   ? nResult - APP_BONUS
   RETURN

STATIC PROCEDURE BuildTwo()
   RETURN
