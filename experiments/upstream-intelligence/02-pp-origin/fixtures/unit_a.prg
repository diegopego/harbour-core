#include "shared.ch"
STATIC s_cCalls := ""

PROCEDURE Main()
   QOut( APPLY( Tick() ) )
   QOut( s_cCalls )
RETURN

#include "functions.ch"
