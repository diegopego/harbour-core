STATIC s_cCalls := ""

PROCEDURE Main( cMode )
   LOCAL lKeep := cMode != "false"
#ifdef VARIABLE
   QOut( IIF( lKeep, Tick(), RightHit() ) )
#else
   QOut( IIF( .T., Tick(), RightHit() ) )
#endif
   QOut( s_cCalls )
RETURN

#include "functions.ch"
